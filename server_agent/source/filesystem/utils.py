def get_file_dump(filename: str, last_line: int) -> (int, list[str]):
    with open(filename, 'r', encoding='utf-8') as file:
        for _ in range(last_line):
            if next(file, None) is None:
                return 0, []

        result: list[str] = []
        for line in file:
            last_line += 1
            result.append(line)

        return last_line, result
