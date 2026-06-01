# URL로 전체 뉴스를 가져와서 요약
# 하지만 문장의 구성요소로 요약하기때문에 짧은 뉴스 등의 경우에는 안될수도있다.
# 또한 ~기자 및 뉴스 태그 등이 있을수도 있고 중간 광고 텍스트가 들어가있을수도있어
# 전처리 및 후처리가 필요하다.

import requests
from bs4 import BeautifulSoup
from summa.summarizer import summarize

#url = "http://www.ftoday.co.kr/news/articleView.html?idxno=346885"
url = "https://n.news.naver.com/article/082/0001344043?cds=news_media_pc&type=editn"
response = requests.get(url)
soup = BeautifulSoup(response.text, "html.parser")

# 예시: 본문이 <div class="news_article"> 안에 있다고 가정
#article = soup.find("div", class_="article-body")
article = soup.find("div", class_="newsct_article _article_body")

preprocessing_text=""

if article:
    text = article.get_text(strip=True)
    summarize_text = summarize(text)
    print("뉴스 본문 : ")
    print(text)

    print("뉴스 요약 글 : ")
    print(summarize_text)
