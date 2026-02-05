import math

# YOLOv8 关键点名称列表
YOLOV8_KEYPOINTS = [
    "nose",
    "left_eye", "right_eye",
    "left_ear", "right_ear",
    "left_shoulder", "right_shoulder",
    "left_elbow", "right_elbow",
    "left_wrist", "right_wrist",
    "left_hip", "right_hip",
    "left_knee", "right_knee",
    "left_ankle", "right_ankle"
]

# 定义关节角度计算所需的三点 (A, B, C)，计算以 B 为顶点的角度
ANGLE_JOINTS = {
    "left_knee": ("left_hip", "left_knee", "left_ankle"),
    "right_knee": ("right_hip", "right_knee", "right_ankle"),
    "left_elbow": ("left_shoulder", "left_elbow", "left_wrist"),
    "right_elbow": ("right_shoulder", "right_elbow", "right_wrist"),
}

def _euclidean(p1, p2):
    """计算两点间的欧几里得距离"""
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

def _align_sequences(std_seq, usr_seq):
    """
    对齐标准动作序列和用户动作序列

    取最短序列长度，按 frame_index 顺序对齐。

    :param std_seq: 标准动作序列
    :param usr_seq: 用户动作序列
    :return: 对齐后的 (std_seq, usr_seq) 元组
    """
    length = min(len(std_seq), len(usr_seq))
    return std_seq[:length], usr_seq[:length]

def score_action_by_angle(standard_action: dict, user_action: dict) -> dict:
    """
    基于关节角度的动作评分算法

    核心逻辑：
    1. 遍历每一帧，计算关键关节（如膝盖、肘部）的弯曲角度。
    2. 计算用户动作角度与标准动作角度的差异。
    3. 根据差异大小计算得分（差异越小，得分越高）。
    4. 生成反馈建议。

    :param standard_action: 标准动作数据
    :param user_action: 用户动作数据
    :return: 评分结果字典，包含总分、关节得分和反馈建议
    """
    std_seq = standard_action["sequence"]
    usr_seq = user_action["sequence"]

    length = min(len(std_seq), len(usr_seq))

    # 初始化各关节的角度差异累积值
    angle_diff_sum = {joint: 0.0 for joint in ANGLE_JOINTS}

    for i in range(length):
        std_kp = std_seq[i]["keypoints"]
        usr_kp = usr_seq[i]["keypoints"]

        for joint, (a, b, c) in ANGLE_JOINTS.items():
            # 确保三个关键点都存在
            if a in std_kp and b in std_kp and c in std_kp:
                std_angle = _angle(std_kp[a], std_kp[b], std_kp[c])
                usr_angle = _angle(usr_kp[a], usr_kp[b], usr_kp[c])

                angle_diff_sum[joint] += abs(std_angle - usr_angle)

    # 计算平均差异并转换为分数
    joint_scores = {}
    for joint, diff_sum in angle_diff_sum.items():
        avg_diff = diff_sum / max(length, 1)

        # 评分公式：100 - 平均差异 * 1.2
        score = max(0.0, 100 - avg_diff * 1.2)
        joint_scores[joint] = round(score, 2)

    # 计算总分 (各关节得分的平均值)
    total_score = round(
        sum(joint_scores.values()) / len(joint_scores), 2
    )

    feedback = _generate_angle_feedback(joint_scores)

    return {
        "total_score": total_score,
        "joint_scores": joint_scores,
        "feedback": feedback
    }

def _generate_angle_feedback(joint_scores: dict) -> list[str]:
    """
    根据关节得分生成反馈建议

    :param joint_scores: 关节得分字典
    :return: 反馈建议字符串列表
    """
    feedback = []

    for joint, score in joint_scores.items():
        if score < 60:
            feedback.append(f"{_joint_name_cn(joint)}弯曲幅度明显不足")
        elif score < 80:
            feedback.append(f"{_joint_name_cn(joint)}角度控制不够稳定")

    if not feedback:
        feedback.append("关节角度控制良好，动作标准")

    return feedback

def _joint_name_cn(joint: str) -> str:
    """
    获取关节的中文名称

    :param joint: 关节英文名
    :return: 关节中文名
    """
    mapping = {
        "left_knee": "左膝",
        "right_knee": "右膝",
        "left_elbow": "左肘",
        "right_elbow": "右肘",
        "left_shoulder": "左肩",
        "right_shoulder": "右肩",
        "left_hip": "左髋",
        "right_hip": "右髋"
    }
    return mapping.get(joint, joint)

def _angle(a, b, c):
    """
    计算 ∠ABC 的角度（B 为顶点）

    利用向量点积公式计算夹角。

    :param a: 点 A [x, y, score]
    :param b: 点 B [x, y, score] (顶点)
    :param c: 点 C [x, y, score]
    :return: 角度 (度数)
    """
    ba = (a[0] - b[0], a[1] - b[1])
    bc = (c[0] - b[0], c[1] - b[1])

    dot = ba[0] * bc[0] + ba[1] * bc[1]
    mag_ba = math.sqrt(ba[0] ** 2 + ba[1] ** 2)
    mag_bc = math.sqrt(bc[0] ** 2 + bc[1] ** 2)

    if mag_ba == 0 or mag_bc == 0:
        return 0.0

    # 限制余弦值在 [-1, 1] 范围内，防止浮点误差导致 acos 报错
    cos_angle = max(-1.0, min(1.0, dot / (mag_ba * mag_bc)))
    return math.degrees(math.acos(cos_angle))
