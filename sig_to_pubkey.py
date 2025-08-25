#!/usr/bin/env python3
"""
Извлечение сертификата и открытого ключа из цифровой подписи:
doc.sig -> cert_from_sig.pem -> pub_from_sig.pem -> отпечаток SHA256

Этот скрипт использует контейнеры Docker с поддержкой ГОСТ, поскольку стандартный OpenSSL
не поддерживает алгоритмы ГОСТ на большинстве систем.
"""

import os
import sys
import subprocess
import hashlib
from pathlib import Path


def extract_certificate_from_signature(sig_file_path, cert_output_path):
    """Извлечь сертификат из подписи PKCS#7 с помощью Docker"""
    print("=== Шаг 1: Извлечение сертификата из подписи ===")
    print(f"Входной файл: {sig_file_path}")
    print(f"Выходной файл: {cert_output_path}")
    
    try:
        # Убедиться, что каталог вывода существует
        os.makedirs(os.path.dirname(cert_output_path), exist_ok=True)
        
        # Преобразовать пути Windows для Docker
        work_dir = os.path.abspath(".").replace("\\", "/").replace("C:", "/c")
        
        # Метод 1: попробовать docker-compose
        cmd = [
            "docker", "compose", "run", "--rm", "crypto", "-lc",
            f"openssl pkcs7 -inform DER -in /work/{os.path.basename(sig_file_path)} -print_certs -out /certs/{os.path.basename(cert_output_path)} && echo 'Certificate extracted'"
        ]
        
        print(f"Пробую метод через docker-compose...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0 and os.path.exists(cert_output_path):
            print("Сертификат успешно извлечён через docker-compose")
            return True
        
        # Метод 2: команда docker напрямую
        print(f"Пробую прямой запуск docker...")
        current_dir = os.getcwd().replace("\\", "/")
        if current_dir.startswith("C:"):
            current_dir = "/c" + current_dir[2:]
        
        cmd = [
            "docker", "run", "--rm", 
            "-v", f"{current_dir}:/work",
            "alpine/openssl", 
            "pkcs7", "-inform", "DER", 
            "-in", f"/work/{os.path.basename(sig_file_path)}",
            "-print_certs", 
            "-out", f"/work/{cert_output_path.replace(os.path.sep, '/')}"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print("Сертификат успешно извлечён при прямом запуске docker")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"Ошибка команды Docker: {e.stderr}")
        return False
    except Exception as e:
        print(f"Ошибка при извлечении сертификата: {e}")
        return False


def extract_public_key_from_certificate(cert_path, pubkey_path):
    """Извлечь открытый ключ из сертификата с помощью Docker с поддержкой ГОСТ"""
    print("=== Шаг 2: Извлечение открытого ключа из сертификата ===")
    print(f"Входной файл: {cert_path}")
    print(f"Выходной файл: {pubkey_path}")
    
    try:
        # Убедиться, что каталог вывода существует
        os.makedirs(os.path.dirname(pubkey_path), exist_ok=True)
        
        current_dir = os.getcwd().replace("\\", "/")
        if current_dir.startswith("C:"):
            current_dir = "/c" + current_dir[2:]
        
        # Метод 1: rnix/openssl-gost (рекомендуется для ГОСТ)
        cmd = [
            "docker", "run", "--rm",
            "-v", f"{current_dir}:/work",
            "rnix/openssl-gost",
            "sh", "-lc",
            f"openssl x509 -in /work/{cert_path.replace(os.path.sep, '/')} -pubkey -noout -out /work/{pubkey_path.replace(os.path.sep, '/')} && echo 'Public key extracted'"
        ]
        
        print("Пробую rnix/openssl-gост...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0 and os.path.exists(pubkey_path):
            print("Открытый ключ успешно извлечён с помощью rnix/openssl-gost")
            return True
        
        # Метод 2: альтернативный образ с ГОСТ
        print("Пробую альтернативный образ с поддержкой ГОСТ...")
        cmd = [
            "docker", "run", "--rm",
            "-v", f"{current_dir}:/work",
            "pzh/gost-openssl",
            "openssl", "x509",
            "-in", f"/work/{cert_path.replace(os.path.sep, '/')}",
            "-pubkey", "-noout",
            "-out", f"/work/{pubkey_path.replace(os.path.sep, '/')}"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print("Открытый ключ успешно извлечён с помощью альтернативного образа ГОСТ")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"Ошибка команды Docker (ГОСТ): {e.stderr}")
        print("Примечание: Эта ошибка возможна, если подпись использует алгоритмы ГОСТ")
        print("Стандартный OpenSSL не поддерживает ГОСТ — нужен специализированный Docker-образ")
        return False
    except Exception as e:
        print(f"Ошибка при извлечении открытого ключа: {e}")
        return False


def calculate_sha256_fingerprint(pubkey_path):
    """Вычислить отпечаток SHA256 открытого ключа"""
    print("=== Шаг 3: Вычисление отпечатка SHA256 ===")
    
    try:
        # Метод 1: попытаться получить формат DER с помощью Docker
        current_dir = os.getcwd().replace("\\", "/")
        if current_dir.startswith("C:"):
            current_dir = "/c" + current_dir[2:]
        
        cmd = [
            "docker", "run", "--rm",
            "-v", f"{current_dir}:/work",
            "rnix/openssl-gost",
            "openssl", "pkey", "-pubin",
            "-in", f"/work/{pubkey_path.replace(os.path.sep, '/')}",
            "-outform", "DER"
        ]
        
        result = subprocess.run(cmd, capture_output=True)
        
        if result.returncode == 0 and result.stdout:
            der_data = result.stdout
            sha256_hash = hashlib.sha256(der_data).hexdigest()
            fingerprint = ':'.join(sha256_hash[i:i+2] for i in range(0, len(sha256_hash), 2))
            
            print(f"Длина DER: {len(der_data)} байт")
            print(f"Хэш SHA256: {sha256_hash}")
            print(f"Отпечаток SHA256: {fingerprint}")
            
            return fingerprint, sha256_hash
        
        # Метод 2: резервный вариант — хэш содержимого PEM-файла
        print("Метод через DER не сработал, использую резервный вариант (PEM)...")
        with open(pubkey_path, 'rb') as f:
            pem_data = f.read()
        
        sha256_hash = hashlib.sha256(pem_data).hexdigest()
        fingerprint = ':'.join(sha256_hash[i:i+2] for i in range(0, len(sha256_hash), 2))
        
        print(f"Размер PEM-файла: {len(pem_data)} байт")
        print(f"Хэш SHA256 (PEM): {sha256_hash}")
        print(f"Отпечаток SHA256: {fingerprint}")
        
        return fingerprint, sha256_hash
        
    except Exception as e:
        print(f"Ошибка при вычислении отпечатка: {e}")
        return None, None


def check_docker():
    """Проверить доступность Docker"""
    try:
        result = subprocess.run(["docker", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"Docker доступен: {result.stdout.strip()}")
            return True
        else:
            print("Docker недоступен")
            return False
    except FileNotFoundError:
        print("Docker не найден в PATH")
        return False
    except Exception as e:
        print(f"Ошибка при проверке Docker: {e}")
        return False


def main():
    if len(sys.argv) != 2:
        print("Использование: python sig_to_pubkey.py <файл_подписи>")
        print("Пример: python sig_to_pubkey.py doc.sig")
        print("\nЭтот скрипт извлекает сертификат и открытый ключ из цифровой подписи")
        print("Требования: Docker с OpenSSL и поддержкой ГОСТ")
        sys.exit(1)
    
    sig_file_path = sys.argv[1]
    
    if not os.path.exists(sig_file_path):
        print(f"Ошибка: файл {sig_file_path} не найден")
        sys.exit(1)
    
    # Проверить доступность Docker
    if not check_docker():
        print("ОШИБКА: Для работы скрипта требуется Docker")
        print("Пожалуйста, установите Docker и убедитесь, что он запущен")
        sys.exit(1)
    
    # Определить пути вывода
    base_name = Path(sig_file_path).stem
    certs_dir = Path("certs")
    certs_dir.mkdir(exist_ok=True)
    
    cert_path = certs_dir / f"cert_from_{base_name}.pem"
    pubkey_path = certs_dir / f"pub_from_{base_name}.pem"
    
    print("=== Цепочка анализа цифровой подписи ===")
    print(f"Входной файл: {sig_file_path}")
    print(f"Файл сертификата: {cert_path}")
    print(f"Файл открытого ключа: {pubkey_path}")
    print("=" * 50)
    
    # Шаг 1: Извлечь сертификат из подписи
    if not extract_certificate_from_signature(sig_file_path, str(cert_path)):
        print("ОШИБКА: Не удалось извлечь сертификат из подписи")
        sys.exit(1)
    
    # Убедиться, что сертификат создан, и получить размер
    if os.path.exists(cert_path):
        cert_size = os.path.getsize(cert_path)
        print(f"Сертификат извлечён: {cert_size} байт")
    else:
        print("ОШИБКА: Файл сертификата не был создан")
        sys.exit(1)
    
    # Шаг 2: Извлечь открытый ключ из сертификата
    if not extract_public_key_from_certificate(str(cert_path), str(pubkey_path)):
        print("ОШИБКА: Не удалось извлечь открытый ключ из сертификата")
        print("Вероятно, причина — требования алгоритмов ГОСТ")
        sys.exit(1)
    
    # Убедиться, что открытый ключ создан, и получить размер
    if os.path.exists(pubkey_path):
        pubkey_size = os.path.getsize(pubkey_path)
        print(f"Открытый ключ извлечён: {pubkey_size} байт")
    else:
        print("ОШИБКА: Файл открытого ключа не был создан")
        sys.exit(1)
    
    # Шаг 3: Вычислить отпечаток SHA256
    fingerprint, sha256_hash = calculate_sha256_fingerprint(str(pubkey_path))
    if not fingerprint:
        print("ПРЕДУПРЕЖДЕНИЕ: Не удалось вычислить точный отпечаток")
    
    print("\n" + "=" * 60)
    print("АНАЛИЗ ПОДПИСИ ЗАВЕРШЁН!")
    print("=" * 60)
    print(f"Цепочка: {sig_file_path} -> {cert_path} -> {pubkey_path}")
    print(f"Сертификат: {cert_path} ({cert_size} байт)")
    print(f"Открытый ключ:  {pubkey_path} ({pubkey_size} байт)")
    if fingerprint:
        print(f"Хэш SHA256: {sha256_hash}")
        print(f"Отпечаток: {fingerprint}")
    print("=" * 60)


if __name__ == "__main__":
    main()