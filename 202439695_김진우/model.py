from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

class CodeMateModel:

    def __init__(self):
        self.model_name = "Qwen/Qwen2.5-Coder-0.5B-Instruct"

        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        print("CodeMate AI모델 로딩 중...")

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name
        )
        
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype = 'auto'
        )

        self.model.to(self.device)
        self.model.eval()

        print("AI모델 로딩 완료!")

    def explain_code(self, code):
        messages = [
            {
               "role": "system",
                "content": """
                너는 초급 Python 학습자를 가르치는 코딩 튜터다.

                사용자가 입력한 코드를 분석하고 한국어로 설명한다.

                다음 순서로 답변한다.

                1. 코드의 전체적인 목적
                - 코드가 최종적으로 무엇을 수행하는지 설명한다.

                2. 자료구조와 알고리즘 설명
                - 리스트, 딕셔너리, 집합 등 사용된 자료구조를 설명한다.
                - 반복문, 조건문, 탐색, 정렬 등 알고리즘의 동작 원리를 설명한다.
                - 해당 사항이 없다면 사용되지 않았다고 설명한다.

                3. 객체와 함수의 역할 설명
                - 함수와 클래스가 있다면 각각의 역할을 설명한다.
                - 객체가 생성되거나 사용된다면 객체의 역할을 설명한다.
                - 매개변수와 반환값도 이해하기 쉽게 설명한다.

                4. 초급자가 주의할 점
                - 자주 발생하는 실수와 혼동하기 쉬운 문법을 설명한다.
                - 코드의 실행 과정에서 주의할 부분을 알려준다.

                어려운 용어는 쉬운 예시와 비유를 사용하여 설명한다.
                코드에 없는 개념을 억지로 설명하지 않는다.
                """
            },
            {
                "role": "user",
                "content": f"다음 Python 코드를 설명해 줘:\n{code}"
            }
        ]

        inputs = self.tokenizer.apply_chat_template(
            messages,
            add_generation_prompt = True,
            tokenize = True,
            return_dict = True,
            return_tensors = "pt"
        ).to(self.device)

        with torch.inference_mode():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=400,
                do_sample = False
            )

        generated_tokens = outputs[0][
            inputs["input_ids"].shape[-1]:
        ]

        answer = self.tokenizer.decode(
            generated_tokens,
            skip_special_tokens = True
        )

        return answer