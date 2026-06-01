import os
import json
import urllib.parse
import urllib.request
from newspaper import Article
from bs4 import BeautifulSoup
from ..config.setttings import settings
import requests
from urllib.parse import urlparse

# 내 네이버 developer계정
client_id = settings.naver_api_id
client_secret = settings.naver_api_secret

# 뉴스URL을 가져온 뒤 본문 태그 위치 저장용 json파일
MAPPING_FILE = settings.json_mapping_file_name

with open(MAPPING_FILE, "r", encoding="utf-8") as f:
    class_mapping = json.load(f)

JSON_PATH = settings.json_news_img

with open(JSON_PATH, "r", encoding="utf-8") as f:
    news_img = json.load(f)

def save_mapping():
    with open("news_tag_mapping.json", "w", encoding="utf-8") as f:
        json.dump(class_mapping, f, ensure_ascii=False, indent=4)

#뉴스가져오는 네이버api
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

#url로 본문가져오는 api
def extract_full_text_and_thumbnail(url):
    domain = url.split("/")[2]  # 뉴스 도메인
    # news_class_mapping.json 파일에 뉴스 도메인이 있다면
    # BeautifulSoup로 본문 가져오기
    if domain in class_mapping:
        try:
            res = urllib.request.urlopen(url)
            soup = BeautifulSoup(res.read(), "html.parser")
            img = get_news_thumbnail_from_soup(soup, url)
            article_div = soup.find("div", class_=class_mapping[domain])
            if article_div:
                text = article_div.get_text(strip=True)
                return [text, img]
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
            img = get_news_thumbnail_from_soup(soup, url)
            # newspaper3k에서 본문담긴 p태그의 부모 div class명 json에 저장
            first_p = soup.find("p")
            if first_p and first_p.parent.name == "div":
                class_name = first_p.parent.get("class")
                if class_name:
                    class_mapping[domain] = class_name[0]
                    save_mapping()
        except:
            pass
        return [text, img]
    except Exception as e:
        print(f"[newspaper3k 실패] {url}: {e}")
        return None

def get_news_thumbnail_from_soup(soup, news_url):
    for img in soup.find_all("img"):
        src = img.get("src")
        if not src:
            continue
        raw_src = src

        for prefix in news_img.values():
            if prefix in raw_src:
                if raw_src.startswith("//"):
                    raw_src = "https:" + raw_src
                elif raw_src.startswith("/"):
                    parsed = urlparse(news_url)
                    raw_src = f"{parsed.scheme}://{parsed.netloc}{raw_src}"
                return raw_src

        if src.startswith("//"):
            src = "https:" + src
        elif src.startswith("/"):
            parsed = urlparse(news_url)
            src = f"{parsed.scheme}://{parsed.netloc}{src}"

        for prefix in news_img.values():
            if prefix in src:
                return src

    og_image = soup.find("meta", property="og:image")
    if og_image:
        src = og_image.get("content")
        if src:
            for prefix in news_img.values():
                if prefix in src:
                    return src
    return None



#----def get_news_thumbnail_from_soup(news_url):
#resp = requests.get(news_url, timeout=5)
#soup = BeautifulSoup(resp.text, "html.parser")
# if __name__ == "__main__":
#     #test_url = "https://news.jtbc.co.kr/article/NB12273135"
#     #test_url = "https://www.breaknews.com/1165607"
#     test_url = "https://www.breaknews.com/1165866"
#     thumbnail = get_news_thumbnail(test_url)
#
#     if thumbnail:
#         print("Thumbnail URL:", thumbnail)
#     else:
#         print("No matching thumbnail found")