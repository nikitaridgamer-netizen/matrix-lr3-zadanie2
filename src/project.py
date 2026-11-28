import requests
from input_project import input_project
from output_project import output_project


def main():
    matritsa, k = input_project()
    output_project(matritsa, "Исходная матрица:")

    payload = {
        "matrix": matritsa,
        "column": k
    }

    print("Отправка данных на сервер...")
    url = "http://127.0.0.1:8000/api/delete_column"

    try:
        response = requests.post(url, json=payload)
    except requests.exceptions.RequestException:
        print("Ошибка: сервер недоступен.")
        return

    if response.status_code == 200:
        data = response.json()
        if data["status"] == "success":
            output_project(data["result_matrix"], "Матрица после удаления:")
        else:
            print("Ошибка обработки на сервере.")

    input("")


if __name__ == "__main__":
    main()
