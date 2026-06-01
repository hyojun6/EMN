import os
import json
import urllib.parse
import urllib.request
from newspaper import Article
from bs4 import BeautifulSoup

url = "https://www.joongang.co.kr/article/25382589"

res = urllib.request.urlopen(url)
soup = BeautifulSoup(res.read(), "html.parser")
# newspaper3k에서 본문담긴 p태그 부모 div class명 json에 저장
first_p = soup.find("p")

print(first_p)