import os
import json
import urllib.parse
import urllib.request
from newspaper import Article
from bs4 import BeautifulSoup
from app.config.setttings import settings

client_id = settings.naver_api_id
client_secret = settings.naver_api_secret

# 뉴스URL을 가져온 뒤 본문 태그 위치 저장용 json파일
MAPPING_FILE = "news_class_mapping.json"

if os.path.exists(MAPPING_FILE):
    with open(MAPPING_FILE, "r", encoding="utf-8") as f:
        class_mapping = json.load(f)
else:
    class_mapping = {}

def save_mapping():
    with open(MAPPING_FILE, "w", encoding="utf-8") as f:
        json.dump(class_mapping, f, ensure_ascii=False, indent=4)


def fetch_news(keyword, display=5):
    encText = urllib.parse.quote(keyword)
    url = f"https://openapi.naver.com/v1/search/news.json?query={encText}&display={display}"
    request = urllib.request.Request(url)
    request.add_header("X-Naver-Client-Id", client_id)
    request.add_header("X-Naver-Client-Secret", client_secret)
    response = urllib.request.urlopen(request)
    if response.getcode() != 200:
        raise Exception(f"API Error: {response.getcode()}")
    data = json.loads(response.read().decode('utf-8'))
    return data['items']

def extract_full_text(url):
    domain = url.split("/")[2]  # 뉴스 도메인
    # news_class_mapping.json 파일에 뉴스 도메인이 있다면
    # BeautifulSoup로 본문 가져오기
    if domain in class_mapping:
        try:
            res = urllib.request.urlopen(url)
            soup = BeautifulSoup(res.read(), "html.parser")
            article_div = soup.find("div", class_=class_mapping[domain])
            if article_div:
                return article_div.get_text(strip=True)
        except Exception as e:
            print(f"[BS 실패] {url}: {e}")

    # json에 없는 뉴스 도메인이라면 newspaper3k 사용
    try:
        article = Article(url)
        article.download()
        article.parse()
        text = article.text
        try:
            res = urllib.request.urlopen(url)
            soup = BeautifulSoup(res.read(), "html.parser")
            # newspaper3k에서 본문담긴 p태그의 부모 div class명 json에 저장
            first_p = soup.find("p")
            if first_p and first_p.parent.name == "div":
                class_name = first_p.parent.get("class")
                if class_name:
                    class_mapping[domain] = class_name[0]
                    save_mapping()
        except:
            pass
        return text
    except Exception as e:
        print(f"[newspaper3k 실패] {url}: {e}")
        return None

def main():
    #keyword = "리그 오브 레전드"
    keyword = ""
    news_items = fetch_news(keyword)
    for item in news_items:
        title = item['title']
        url = item['originallink']
        print(f"Title: {title}")
        print(f"New URL: {url}")
        full_text = extract_full_text(url)
        #print(f"Full Text: {full_text[:500]}...")  #나중에 지우면 되긴하는데 글자수존나많은뉴스조심
        print(f"Full Text: {full_text}")
        print("-"*80)

if __name__ == "__main__":
    main()