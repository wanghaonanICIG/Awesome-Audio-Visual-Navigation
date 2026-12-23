"""两次听声找电话。地图坐标为（东，北），距离单位为米。"""

from math import hypot, sqrt

MIC_SPACING = 0.18
SOUND_SPEED = 343
PHONE = (2, 3)


def max_lag(rate):
    """从一只麦克风传播到另一只所需的采样间隔数。"""
    return rate * MIC_SPACING / SOUND_SPEED


def record(source, north, facing, rate):
    """机器人位于 (0, north)，面北时 facing 为 +1，面南时为 -1。"""
    east, dy = source[0], source[1] - north
    # 远场近似。右耳先听到时，左耳的波形向后平移。
    lag = round(max_lag(rate) * facing * east / hypot(east, dy))
    pulse = [-1, 3, -2, -4, 1, 2, 4, -3]
    left = [0] * round(rate * 0.025)
    right = left.copy()
    start = len(left) // 2
    right[start:start + len(pulse)] = pulse
    left[start + lag:start + lag + len(pulse)] = pulse
    return left, right


def estimate_lag(left, right, rate):
    """在可能的时差内，逐个试出两段波形最对齐的偏移。

    >>> left, right = record(PHONE, 0, +1, 16000)
    >>> estimate_lag(left, right, 16000), estimate_lag(right, left, 16000)
    (5, -5)
    >>> estimate_lag([0] * 400, [0] * 400, 16000)
    Traceback (most recent call last):
    ...
    ValueError: 没有唯一的正相关峰
    """
    limit = round(max_lag(rate))
    scores = {}
    for k in range(-limit, limit + 1):
        # 只累加重叠部分，避免负下标绕到数组末尾。
        overlap = range(max(0, -k), min(len(left) - k, len(right)))
        scores[k] = sum(left[i + k] * right[i] for i in overlap)
    best = max(scores, key=scores.get)
    if scores[best] <= 0 or list(scores.values()).count(scores[best]) != 1:
        raise ValueError("没有唯一的正相关峰")
    return best


def locate(lag_a, lag_b, rate, baseline):
    """已知电话在 A 点以北，B 点向南移动了 baseline 米并面南。

    >>> x, y = locate(5, -4, 16000, 1)
    >>> round(x, 2), round(y, 2)
    (2.01, 2.72)
    >>> locate(2, -2, 8000, 1)
    Traceback (most recent call last):
    ...
    ValueError: 方位平行，无法定位
    """
    def slope(k):
        # 每向北 1 米，向东偏多少米？
        q = max_lag(rate)
        if abs(k) >= q:
            raise ValueError("无法换算为朝北的方位")
        return k / sqrt(q * q - k * k)

    a, b = slope(lag_a), slope(-lag_b)  # B 点的右手指向西
    if a == b:
        raise ValueError("方位平行，无法定位")
    y = baseline * b / (a - b)
    if y <= 0:
        raise ValueError("交点与电话在北侧的条件冲突")
    return a * y, y


def route_length(stop, baseline):
    """沿南北或东西方向经唯一门洞 (1, -1) 到停止格，格长 1 米。

    >>> route_length((2, 3), 1), route_length((2, 3), 2)
    (7, 9)
    """
    x, y = stop
    if x < 2 or y < 0:
        raise ValueError("停止格不在目标房间内")
    # 从 A 向南到 B，返回门前，向东过门，再向北到停止格。
    return baseline + (baseline - 1) + x + (y + 1)


def run(rate, baseline):
    left, right = record(PHONE, 0, +1, rate)
    lag_a = estimate_lag(left, right, rate)
    left, right = record(PHONE, -baseline, -1, rate)
    lag_b = estimate_lag(left, right, rate)
    print(f"{rate} Hz  间隔 {baseline} m  A {lag_a:+d}  B {lag_b:+d}", end="  ")
    try:
        x, y = locate(lag_a, lag_b, rate, baseline)
        stop = (round(x), round(y))
        length = route_length(stop, baseline)
    except ValueError as error:
        print(error)
        return
    error_m = hypot(x - PHONE[0], y - PHONE[1])
    result = "成功" if stop == PHONE else "失败"
    print(f"估计 ({x:.2f}, {y:.2f})  误差 {error_m:.2f} m  停在 {stop}  路长 {length} m  {result}")


if __name__ == "__main__":
    for rate, baseline in [(16000, 1), (8000, 1), (32000, 1), (32000, 2)]:
        run(rate, baseline)
