def search_keywords(data: list[str], keywords: list[str]) -> list[(str, int)]:
    line_number = 0
    result: list[(str, int)] = []
    for line in data:
        for word in keywords:
            if word in line:
                result.append((word, line_number))
        line_number += 1
    return result
