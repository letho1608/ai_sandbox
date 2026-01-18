from typing import Dict, Any, Optional
import json

class AgentPrompts:
    @staticmethod
    def hypothesis_gen(goal: str, context: str) -> str:
        return f"""
        Vai trò: Bạn là kỹ sư nghiên cứu AI.
        Nhiệm vụ: Đặt giả thuyết để giải quyết vấn đề sau.
        
        Mục tiêu: {goal}
        
        Ngữ cảnh & Lịch sử thử nghiệm:
        {context}
        
        Yêu cầu:
        1. Đưa ra ít nhất 1 giả thuyết khả thi.
        2. Mỗi giả thuyết phải có phương pháp kiểm chứng (những việc cần làm).
        3. Dự đoán kết quả và rủi ro.
        
        OUTPUT JSON FORMAT (CHỈ TRẢ VỀ JSON HỢP LỆ, KHÔNG EXPLANATION):
        {{
          "hypotheses": [
            {{
              "id": "H<number>",
              "idea": "<mô tả ngắn gọn ý tưởng>",
              "expected_result": "<kết quả kỳ vọng để so sánh>",
              "risk": "low|medium|high"
            }}
          ]
        }}
        """

    @staticmethod
    def plan_gen(hypothesis: Dict[str, Any]) -> str:
        return f"""
        Vai trò: Bạn là kỹ sư hệ thống (DevOps).
        Nhiệm vụ: Lập kế hoạch thực thi chi tiết cho giả thuyết đã chọn.
        
        Giả thuyết:
        {json.dumps(hypothesis, ensure_ascii=False)}
        
        Yêu cầu:
        1. Liệt kê các lệnh shell (bash) cần chạy để kiểm chứng giả thuyết.
        2. Các lệnh phải chạy được trong môi trường Linux (Debian/Ubuntu).
        3. Nếu cần tạo file, dùng lệnh `echo "content" > file`.
        4. Ưu tiên các lệnh kiểm tra (check) trước khi thực hiện (action).
        
        OUTPUT JSON FORMAT (CHỈ TRẢ VỀ JSON HỢP LỆ):
        {{
            "commands": [
                "ls -la",
                "python --version"
            ],
            "timeout": 30
        }}
        """

    @staticmethod
    def evaluation_gen(hypothesis: Dict[str, Any], result: str, expected: str) -> str:
        return f"""
        Vai trò: Bạn là người kiểm định chất lượng (QA).
        Nhiệm vụ: Đánh giá kết quả thử nghiệm so với kỳ vọng.
        
        Giả thuyết ban đầu: {json.dumps(hypothesis, ensure_ascii=False)}
        Kỳ vọng: {expected}
        
        Kết quả thực tế (Logs):
        {result}
        
        Yêu cầu:
        1. So sánh kỹ lưỡng kết quả thực tế và kỳ vọng.
        2. Đánh giá mức độ thành công (confidence score từ 0.0 đến 1.0).
            - 1.0: Hoàn toàn thành công.
            - 0.0: Thất bại hoàn toàn hoặc lỗi.
        3. Giải thích lý do ngắn gọn.
        
        OUTPUT JSON FORMAT (CHỈ TRẢ VỀ JSON HỢP LỆ):
        {{
          "ranking": ["{hypothesis.get('id', 'H')} success/fail"],
          "reason": "<giải thích>",
          "confidence": <float 0.0-1.0>
        }}
        """

    @staticmethod
    def learning_gen(error_log: str) -> str:
        return f"""
        Vai trò: Bạn là chuyên gia phân tích lỗi (Post-mortem).
        Nhiệm vụ: Rút ra bài học từ sự cố/lỗi.
        
        Logs/Lỗi:
        {error_log}
        
        Yêu cầu:
        1. Nhận diện mẫu lỗi (Pattern).
        2. Rút ra bài học kinh nghiệm (Lesson).
        3. Đề xuất quy tắc (Rule) để tránh lặp lại lỗi này lần sau.
        
        OUTPUT JSON FORMAT (CHỈ TRẢ VỀ JSON HỢP LỆ):
        {{
          "failure_pattern": "<mô tả lỗi code hoặc output>",
          "lesson": "<bài học rút ra>",
          "rule": "<quy tắc cần nhớ, bắt đầu bằng ALWAYS/NEVER...>"
        }}
        """
