from pydantic import BaseModel


class KeywordSearchResult(BaseModel):
    keyword: str
    line: str
    line_number: int


def search_keywords(data: list[str], keywords: list[str]) -> list[KeywordSearchResult]:
    line_number = 0
    result: list[KeywordSearchResult] = []
    for line in data:
        for keyword in keywords:
            if keyword in line:
                result.append(KeywordSearchResult(
                    keyword=keyword,
                    line=line,
                    line_number=line_number
                ))
        line_number += 1
    return result
