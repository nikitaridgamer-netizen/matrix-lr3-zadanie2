def process_project(matritsa, k):
    if not matritsa or k < 1 or any(
        k > len(stroka) for stroka in matritsa
    ):
        print("Ошибка взаимодействия: передан неверный индекс столбца.")
        return matritsa

    for stroka in matritsa:
        stroka.pop(k - 1)

    return matritsa
