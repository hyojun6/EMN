import datetime
from dateutil import parser

from apscheduler.triggers.interval import IntervalTrigger
from fastapi import APIRouter
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from ..databases.repository.category import get_all_categories
from ..databases.repository.news import create_news_batch
from ..databases.schemas.news import NewsCreate
from apscheduler.triggers.cron import CronTrigger
from summa.summarizer import summarize

from ..elasticSearch.es_deps import save_news
from ..news.news_deps import fetch_news, extract_full_text_and_thumbnail
from ..ai.ai_deps import generate

router = APIRouter(prefix="/scheduler")
scheduler = AsyncIOScheduler() # 전역 스케줄러 객체

# 제외할 시간 리스트 근데 이거 쓰지말까 계엄같은거보면 새벽에도 뉴스 올라오는데
EXCLUDED_TIMES = {
    "00:00", "00:30", "01:00", "01:30",
    "02:00", "02:30", "03:00", "03:30", "04:00",
}

async def scheduler_news():
    print("----뉴스 스케줄러 시작----")
    #categorys = ["정치", "한국", "IT"]
    #categorys = [{"word": item.word, "category_id": item.category_id} for item in get_all_categories()]
    categorys = get_all_categories()
    results = []
    for category in categorys:
        news_items = fetch_news(category.word, 3)
        print(f"[DEBUG] 검색어: {category.word}, fetch_news 결과개수: {len(news_items)}")
        print(news_items)

        for item in news_items:
            url = item['link']
            upload_date = item['pubDate']
            text_and_thumbnail = extract_full_text_and_thumbnail(url)
            if text_and_thumbnail is not None:
                clean_text = text_and_thumbnail[0].replace('\n', ' ')
                thumbnail = text_and_thumbnail[1]
            else:
                clean_text = ""
                thumbnail = None

            response = generate(
                """
                    역할: 너는 특정 keyword 관련 뉴스만 선별·요약하는 전문가다.

                    규칙:
                    1. 입력되는 텍스트는 하나의 뉴스 기사 전체이다.
                    2. 뉴스가 keyword(""" + category.word + """)의 핵심 주제와 직접적으로 관련되지 않으면
                       제목/요약/점수 없이 "NULL"만 출력한다.
                    3. 관련된 경우 다음을 생성한다:
                       - 100자 이하 제목
                       - keyword가 반드시 포함된 500자 내외 요약
                       - keyword 관심 독자에게 얼마나 적합한지 0~100 점수
                    4. 출력은 마크다운, 특수문자, 꾸밈, 강조 없이 순수 텍스트만 사용한다.
                    5. 점수 기준(절대적 비율):
                       1순위: 기사 전체 핵심 주제가 keyword와 직접적으로 연결되는가?
                              단순 언급만으로는 ‘관련’으로 보지 않는다.
                       2순위: 사회적 중요성·정보량·위험성·복잡성 등은 1순위 충족 시에만 반영.
                    6. 출력 형식은 아래를 반드시 그대로 사용하라.

                    제목: (제목)
                    ---
                    요약본: (요약)
                    ---
                    점수: (점수)

                    ----
                    아래는 분석할 뉴스 전문이다.
                    뉴스 본문 시작
                    """ + clean_text + """
                    뉴스 본문 끝
                """
            )

            parts = response.split("---")
            title = parts[0].replace("제목:", "").strip() if len(parts) > 0 else ""
            if title != "NULL":
                sum_text = parts[1].replace("요약본:", "").strip() if len(parts) > 1 else ""
                score = parts[2].replace("점수:", "").strip() if len(parts) > 1 else ""

                results.append({
                    "title": title,
                    "url": url,
                    "article": sum_text,
                    "thumbnail": thumbnail,
                    "score": score,
                    "upload_date": upload_date,
                    "category_id": category.category_id
                })


        print(category.word + " : " + str(len(results)) + "개 뉴스 수집됨")

    # DB에 뉴스 저장
    if results:
        try:
            news_create_list = [
                NewsCreate(
                    title=item["title"],
                    url=item["url"],
                    article=item["article"],
                    thumbnail=item["thumbnail"] if item["thumbnail"] else None,
                    score=int(item["score"]) if item["score"].isdigit() else 0,
                    upload_date=parser.parse(item["upload_date"]),
                    category_id=item["category_id"]
                )
                for item in results
            ]
            created_news = create_news_batch(news_create_list)
            print(f"총 {len(created_news)}개의 뉴스가 DB에 저장되었습니다.")

            print("elastic search에 저장 시작")
            for news in created_news:
                save_news(
                    news_id=str(news.news_id),
                    content=news.article
                )
                print(f"{news.news_id}번 뉴스 es에 저장됨")

        except Exception as e:
            print(f"뉴스 저장 중 오류 발생: {e}")

    print("뉴스 스케줄러 종료")
    return

async def my_job():
    now = datetime.datetime.now()
    current_time_str = now.strftime("%H:%M")

    if current_time_str in EXCLUDED_TIMES:
        print(f"[Scheduler] {current_time_str} → 제외 시간 → SKIP")
        return

    print(f"[Scheduler] 작업 실행됨: {now}")

# 스케줄러 설정 함수 (lifespan에서 호출될 것)
def setup_scheduler():
    #정시 + 30분 실행 (원래 의도대로)
    scheduler.add_job(
        # scheduler_job,
        # CronTrigger(minute="0,30"),
        scheduler_news,
        IntervalTrigger(minutes=200),
        id="job_hour_30",
        replace_existing=True
    )

    #이거는 DB관련해서 03시에만 돌아가도록 하면 됨
    # scheduler.add_job(
    #     my_job,
    #     IntervalTrigger(minutes=2),
    #     id="jog_minute",
    #     replace_existing=True
    # )

@router.get("/test")
async def scehduler_test():
    return {"message": "scheduler test api"}