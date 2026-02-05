import sys
import os
import random
import string
from fastapi.testclient import TestClient

# 将项目根目录添加到 sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app

client = TestClient(app)

def random_string(length=8):
    """生成随机字符串"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def test_workflow():
    print("开始 E2E 工作流测试...")
    
    # 1. 注册 (Register)
    username = f"user_{random_string()}"
    password = "password123"
    print(f"1. 注册用户: {username}")
    response = client.post("/auth/register", json={"username": username, "password": password})
    if response.status_code != 200:
        print(f"注册失败: {response.text}")
        sys.exit(1)
    user_id = response.json()["id"]
    print("   -> 成功")

    # 2. 登录 (Login)
    print("2. 用户登录...")
    # 使用表单数据以兼容 OAuth2
    response = client.post("/auth/login", data={"username": username, "password": password})
    if response.status_code != 200:
        print(f"登录失败: {response.text}")
        sys.exit(1)
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("   -> 成功 (获取 Token)")

    # 3. 获取个人信息 (Get Me)
    print("3. 获取用户信息...")
    response = client.get("/users/me", headers=headers)
    if response.status_code != 200:
        print(f"获取个人信息失败: {response.text}")
        sys.exit(1)
    assert response.json()["username"] == username
    print(f"   -> 成功 (用户: {response.json()['username']})")

    # 4. 创建标准动作 (Create Action)
    action_name = f"action_{random_string()}"
    print(f"4. 创建标准动作: {action_name}")
    
    # 模拟标准动作关键点数据 (简化版)
    mock_keypoints = {
        "sequence": [
            {
                "keypoints": {
                    "left_knee": [0.5, 0.5, 0.9],
                    "left_hip": [0.5, 0.2, 0.9],
                    "left_ankle": [0.5, 0.8, 0.9],
                    "right_knee": [0.6, 0.5, 0.9],
                    "right_hip": [0.6, 0.2, 0.9],
                    "right_ankle": [0.6, 0.8, 0.9],
                    "left_elbow": [0.2, 0.5, 0.9],
                    "left_shoulder": [0.2, 0.2, 0.9],
                    "left_wrist": [0.2, 0.8, 0.9],
                    "right_elbow": [0.8, 0.5, 0.9],
                    "right_shoulder": [0.8, 0.2, 0.9],
                    "right_wrist": [0.8, 0.8, 0.9],
                }
            }
        ] * 10 
    }
    
    response = client.post("/actions/", json={
        "name": action_name,
        "description": "测试动作",
        "keypoints": mock_keypoints
    }, headers=headers) 
    
    if response.status_code != 200:
        print(f"创建动作失败: {response.text}")
        sys.exit(1)
    action_id = response.json()["id"]
    print(f"   -> 成功 (动作 ID: {action_id})")

    # 5. 上传/创建视频记录 (Upload Video)
    print("5. 上传视频记录...")
    
    # 创建一个伪造的视频文件内容
    fake_video_content = b"fake video content"
    files = {
        "file": ("test_video.mp4", fake_video_content, "video/mp4")
    }
    
    response = client.post("/videos/upload", files=files, headers=headers)
    
    if response.status_code != 200:
        print(f"上传视频失败: {response.text}")
        sys.exit(1)
    video_id = response.json()["id"]
    video_path = response.json()["file_path"]
    print(f"   -> 成功 (视频 ID: {video_id})")
    
    # 6. 评分 (Score)
    print("6. 动作评分...")
    # 注意: score 接口目前通过 query params 接收 action_id 和 video_path
    response = client.post(f"/scores/?action_id={action_id}&video_path={video_path}", headers=headers)
    if response.status_code != 200:
        print(f"评分失败: {response.text}")
        sys.exit(1)
    score_data = response.json()
    print("   -> 成功!")
    print(f"   -> 总分: {score_data.get('total_score')}")
    print(f"   -> 反馈: {score_data.get('feedback')}")

    print("\n所有系统功能正常! 测试通过。")

if __name__ == "__main__":
    test_workflow()
