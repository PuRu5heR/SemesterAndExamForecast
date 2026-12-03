import io
from pathlib import Path
import urllib.request
import zipfile

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
UCI_ZIP_URL = "https://archive.ics.uci.edu/static/public/320/student+performance.zip"
REQUIRED_FILES = ("student-mat.csv", "student-por.csv")


def print_manual_instructions() -> None:
    print("=== Инструкция по загрузке датасета UCI Student Performance ===")
    print("1. Скачайте архив данных со страницы: https://archive.ics.uci.edu/dataset/320/student")
    print("2. Распакуйте файлы student-mat.csv и student-por.csv в директорию:")
    print(f"   {DATA_DIR}")


def try_auto_download() -> bool:
    """
    Опциональная попытка скачать и распаковать архив UCI.
    При любой ошибке возвращает False и не прерывает выполнение.
    """
    try:
        req = urllib.request.Request(UCI_ZIP_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw_bytes = resp.read()

        # Проверяем сигнатуру ZIP ('PK') перед распаковкой, чтобы не трактовать HTML как архив
        if not raw_bytes.startswith(b"PK"):
            return False

        inner_zips = []
        try:
            with zipfile.ZipFile(io.BytesIO(raw_bytes)) as outer_zip:
                archives = [outer_zip]
                for name in outer_zip.namelist():
                    if name.endswith("student.zip"):
                        iz = zipfile.ZipFile(io.BytesIO(outer_zip.read(name)))
                        inner_zips.append(iz)
                        archives.append(iz)

                extracted = set()
                for req_file in REQUIRED_FILES:
                    for zf in archives:
                        matches = [m for m in zf.namelist() if Path(m).name == req_file]
                        if matches:
                            out_path = DATA_DIR / req_file
                            out_path.write_bytes(zf.read(matches[0]))
                            extracted.add(req_file)
                            break

                return set(REQUIRED_FILES).issubset(extracted)
        finally:
            for iz in inner_zips:
                iz.close()
    except Exception:
        return False


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if all((DATA_DIR / fname).exists() for fname in REQUIRED_FILES):
        print(f"Файлы {REQUIRED_FILES} уже присутствуют в {DATA_DIR}. Загрузка пропущена.")
        return

    print_manual_instructions()
    print("\nПопытка автоматической загрузки архива...")
    if try_auto_download():
        print(f"Файлы {REQUIRED_FILES} успешно распакованы в {DATA_DIR}.")
    else:
        print("Автоматическая загрузка не выполнена. Воспользуйтесь инструкцией выше.")


if __name__ == "__main__":
    main()