from newspaper import Article
from summa.summarizer import summarize
import datetime

url_list = [
    "https://n.news.naver.com/article/082/0001344043?cds=news_media_pc&type=editn",
    "https://n.news.naver.com/article/127/0000038162?cds=news_media_pc&type=editn",
    "https://byline.network/?p=9004111222580348",
    # ... 원하는 URL들을 추가
]

print(f"{len(url_list)}\n")

# RSS 피드의 각 기사를 반복 처리합니다.
for url in url_list:

    # article에 링크 속 뉴스 본문 가져와 저장
    try:
        article = Article(url, language='ko')
        article.download()
        article.parse()
    except Exception as e:
        print(f"기사 처리 중 오류 발생: {url}")
        print(f"오류 내용: {e}\n")
        continue  # 오류가 발생한 기사는 건너뛰고 다음 기사로 넘어감

    # 기사 본문 내용 요약
    NewsFeed = article.text
    now = datetime.datetime.now()
    print("기사 요약 준비완료 현재 시간 : " + now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3])

    NewsSum = summarize(NewsFeed)
    now = datetime.datetime.now()
    print("기사 요약 완료 시간 : " + now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3])

    # 각 기사의 제목, 원문, 요약본을 출력
    print("--------------------------------------------------")
    print(f"기사 제목: {article.title}\n")
    print(f'기사 원문: {NewsFeed}\n')
    print(f"기사 원문 요약:\n{NewsSum}\n")
    print("--------------------------------------------------\n")