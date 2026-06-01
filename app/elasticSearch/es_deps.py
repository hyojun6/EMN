from itertools import count

from elasticsearch import Elasticsearch

# Elasticsearch 클라이언트 생성
es = Elasticsearch("http://localhost:9200")

news_index_settings = {
    "settings": {
        "analysis": {
            "analyzer": {
                "korean": {
                    "type": "custom",
                    "tokenizer": "nori_tokenizer",
                    "filter": ["lowercase"]
                }
            }
        }
    },
    "mappings": {
        "properties": {
            "news_id": {"type": "keyword"},
            "tokens": {"type": "keyword"},
            "content": {"type": "text", "analyzer": "korean"}
        }
    }
}

# 인덱스 생성 (이미 존재하면 무시)
try:
    es.indices.create(index="news", **news_index_settings)
except Exception as e:
    pass  # 인덱스가 이미 존재하면 무시

def extract_tokens(text: str):
    result = es.indices.analyze(
        index="news",
        analyzer="korean",
        text=text
    )
    return [t["token"] for t in result["tokens"]]

def save_news(news_id: str, content: str):
    tokens = extract_tokens(content)

    doc = {
        "news_id": news_id,
        "content": content,
        "tokens": tokens
    }

    es.index(index="news", id=news_id, document=doc)
    return tokens

def split_keywords(query: str):
    return [w.strip() for w in query.split() if w.strip()]

def get_msm(keywords: int) -> int:
    if keywords <= 3:
        return keywords
    elif keywords <= 6:
        return keywords-1
    else:
        return keywords-2

def and_search_content(query: str):
    words = split_keywords(query)
    msm = get_msm(len(words))

    should_queries = [
        {"match": {"content": w}}
        for w in words
    ]

    response = es.search(
        index="news",
        query={
            "bool": {
                "should": should_queries,
                "minimum_should_match": msm
            }
        },
        size=100
    )

    return [hit["_source"]["news_id"] for hit in response["hits"]["hits"]]

# 테스트 코드 - 직접 실행할 때만 동작
if __name__ == "__main__":
    print(and_search_content("이스포츠 게임"))
