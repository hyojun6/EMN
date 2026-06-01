from fastapi import APIRouter
from ..ai.ai_deps import generate
import json

from ..databases.repository.category import get_all_categories

router = APIRouter(prefix="/category")

@router.get("/search-category")
def search_category(word: str):
    search_word = word.lower()
#DB에 있는 카테고리 list. list 중 keyword에 가장 관련있거나 유사한 단어와 list에 없는 단어중 keyword에 대한 정보를 얻고싶어하는 사람에게
#추천하면 좋을 단어를 출력하세요.
    db_category = get_all_categories()

    search_prompt = (
        f"db_category: {db_category} 중 {search_word}에 관심 있는 사람들에게 추천해도 괜찮을 카테고리를 추출하세요. 반드시 연관있어야되며 함께 정보를 습득하기 좋을 카테고리여야합니다.\n"
        f"generative_category: {search_word}에 관심 있는 사람을 위한 키워드 4개를 생성하세요.\n\n"
        "반드시 순수 JSON으로 아래 형식만 반환하세요. 다른 텍스트, 설명, 마크다운 코드 블록은 포함하지 마세요.\n"
        "{\n"
        '    "db_category": ["키워드1", "키워드2", "키워드3", "키워드4", "키워드5"],\n'
        f'    "generative_category": ["{search_word}", "키워드1", "키워드2", "키워드3", "키워드4"]\n'
        "}"
    )

    ai_response = ""
    try:
        ai_response = generate(search_prompt)
        #result_json = json.loads(ai_response) ai가 자꾸 이상한거 추가해서 고침
        cleaned_response = ai_response.strip()

        # ```json ... ``` 지우는거
        if cleaned_response.startswith("```"):
            lines = cleaned_response.split("\n")
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines[-1].strip() == "```":
                lines = lines[:-1]
            cleaned_response = "\n".join(lines).strip()
        result_json = json.loads(cleaned_response)

        return result_json

    except json.JSONDecodeError as e:
        # json아닐때
        print(f"JSON 파싱 실패. 모델 응답: {ai_response}")
        return {"error": "모델이 유효한 JSON을 반환하지 않았습니다."}

    except Exception as e:
        # 그냥 이상할때
        print(f"예상치 못한 오류 발생: {e}")
        return {"error": f"API 처리 중 오류 발생: {str(e)}"}