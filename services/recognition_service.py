from typing import Dict, List
import random
from core.config import USE_MOCK, YOLO_MODEL_PATH

# =========================
# 配置
# =========================

# YOLOv8 Pose 关键点映射表
KEYPOINT_MAP = {
    0: "nose",
    1: "left_eye",
    2: "right_eye",
    3: "left_ear",
    4: "right_ear",
    5: "left_shoulder",
    6: "right_shoulder",
    7: "left_elbow",
    8: "right_elbow",
    9: "left_wrist",
    10: "right_wrist",
    11: "left_hip",
    12: "right_hip",
    13: "left_knee",
    14: "right_knee",
    15: "left_ankle",
    16: "right_ankle",
}

# =========================
# 对外统一入口
# =========================

def recognize_video(video_path: str) -> Dict:
    """
    视频识别主入口

    根据全局配置 USE_MOCK 决定使用 Mock 数据还是真实 YOLO 识别。

    :param video_path: 视频文件路径
    :return: 识别结果字典，包含关键点序列
        {
            "sequence": [
                {
                    "keypoints": {
                        "left_knee": [x, y, conf],
                        ...
                    }
                },
                ...
            ]
        }
    """

    if USE_MOCK:
        return _mock_recognition(video_path)

    return _yolo_recognition(video_path)

# =========================
# Mock 识别
# =========================

def _mock_recognition(video_path: str) -> Dict:
    """
    Mock 识别结果 (用于测试)

    用途：
    - API 联调
    - 评分模块测试
    - 不依赖 YOLO / CUDA 环境

    :param video_path: 视频路径 (仅用于兼容接口，不实际读取)
    :return: 模拟的识别结果字典
    """

    sequence = []

    # 模拟 10 帧动作
    for _ in range(10):
        keypoints = {}

        for name in KEYPOINT_MAP.values():
            keypoints[name] = [
                round(random.uniform(0, 1), 3),   # x 坐标 (归一化)
                round(random.uniform(0, 1), 3),   # y 坐标 (归一化)
                round(random.uniform(0.8, 1), 2)  # 置信度
            ]

        sequence.append({"keypoints": keypoints})

    return {"sequence": sequence}

# =========================
# YOLOv8 Pose 真实识别
# =========================

def _yolo_recognition(video_path: str) -> Dict:
    """
    使用 Ultralytics YOLOv8 Pose 进行视频姿态识别

    输出格式会被适配成评分模块可用的结构。

    :param video_path: 视频文件路径
    :return: 识别结果字典
    :raises RuntimeError: 如果未安装 ultralytics 或 opencv-python
    """

    try:
        from ultralytics import YOLO
        import cv2
    except ImportError:
        raise RuntimeError("请先安装 ultralytics 和 opencv-python")

    model = YOLO(YOLO_MODEL_PATH)

    cap = cv2.VideoCapture(video_path)
    sequence = []

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # YOLO 推理（单帧）
        results = model(frame, verbose=False)

        frame_kp = {}

        for r in results:
            if r.keypoints is None:
                continue

            kps = r.keypoints.xy[0]      # 坐标 (17, 2)
            scores = r.keypoints.conf[0] # 置信度 (17,)

            for idx, name in KEYPOINT_MAP.items():
                x, y = kps[idx].tolist()
                conf = float(scores[idx])
                frame_kp[name] = [x, y, conf]

        if frame_kp:
            sequence.append({"keypoints": frame_kp})

    cap.release()

    return {"sequence": sequence}
