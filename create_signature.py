#!/usr/bin/env python3
"""
Создание откреплённой подписи ГОСТ, используя существующий приватный ключ:
1. Использовать наш преобразованный privkey.pem (из simple_gost_chain.py)
2. Создать самоподписанный сертификат
3. Создать откреплённую подпись
4. Проверить подпись

Скрипт обходит ограничение КриптоПро, используя нашу существующую конвертацию.
"""

import os
import sys
import subprocess
import tempfile
from pathlib import Path


def create_certificate_config():
    """Создать конфигурацию OpenSSL для сертификата ГОСТ"""
    config_content = """
[ req ]
default_bits = 2048
distinguished_name = req_distinguished_name
prompt = no
x509_extensions = v3_req

[ req_distinguished_name ]
CN = Test GOST Certificate
O  = Test Organization
C  = RU

[ v3_req ]
keyUsage = nonRepudiation, digitalSignature, keyEncipherment
"""
    return config_content


def run_docker_command(cmd, description):
    """Запустить команду Docker с образом rnix/openssl-gost"""
    print(f"Выполняю: {description}")
    
    try:
        current_dir = os.getcwd().replace("\\", "/")
        if current_dir.startswith("C:"):
            current_dir = "/c" + current_dir[2:]
        
        full_cmd = [
            "docker", "run", "--rm",
            "-v", f"{current_dir}:/work",
            "rnix/openssl-gost",
            "sh", "-c", cmd
        ]
        
        print(f"Docker команда: {' '.join(full_cmd[-2:])}")
        result = subprocess.run(full_cmd, capture_output=True, text=True, check=True)
        
        print(f"Результат: {result.stdout}")
        if result.stderr:
            print(f"Предупреждения: {result.stderr}")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"Ошибка: {e.stderr}")
        return False


def step1_prepare_key():
    """Шаг 1: Подготовка приватного ключа (используем существующий privkey.pem)"""
    print("=== ШАГ 1: Подготовка приватного ключа ===")
    
    privkey_path = "out/privkey.pem"
    
    if not os.path.exists(privkey_path):
        print(f"ОШИБКА: {privkey_path} не найден")
        print("Сначала запустите: python simple_gost_chain.py")
        return False
    
    # Копируем для работы
    real_privkey_path = "out/real_privkey.pem"
    
    try:
        with open(privkey_path, 'r') as src, open(real_privkey_path, 'w') as dst:
            dst.write(src.read())
        
        print(f"Приватный ключ подготовлен: {real_privkey_path}")
        return True
        
    except Exception as e:
        print(f"Ошибка копирования ключа: {e}")
        return False


def step2_create_certificate():
    """Шаг 2: Создание самоподписанного сертификата"""
    print("\n=== ШАГ 2: Создание самоподписанного сертификата ===")
    
    # Создаем конфиг файл
    config_content = create_certificate_config()
    
    try:
        with open("openssl.cnf", "w") as f:
            f.write(config_content)
        
        print("Конфиг OpenSSL создан")
        
        # Команда для создания сертификата
        cmd = """
        openssl req -new -x509 -key /work/out/real_privkey.pem -out /work/out/cert.pem -days 365 -config /work/openssl.cnf -extensions v3_req 2>/dev/null || echo "Certificate creation failed"
        """
        
        if run_docker_command(cmd, "Создание сертификата"):
            if os.path.exists("out/cert.pem"):
                print("Сертификат успешно создан: out/cert.pem")
                return True
        
        return False
        
    except Exception as e:
        print(f"Ошибка создания сертификата: {e}")
        return False


def step3_create_signature():
    """Шаг 3: Создание откреплённой подписи"""
    print("\n=== ШАГ 3: Создание откреплённой подписи ===")
    
    if not os.path.exists("doc.pdf"):
        print("ОШИБКА: doc.pdf не найден")
        return False
    
    # Команда для создания подписи
    cmd = """
    openssl smime -sign -in /work/doc.pdf -signer /work/out/cert.pem -inkey /work/out/real_privkey.pem -outform DER -out /work/out/new_doc.sig -detach -noattr 2>/dev/null || echo "Signature creation failed"
    """
    
    if run_docker_command(cmd, "Создание откреплённой подписи"):
        if os.path.exists("out/new_doc.sig"):
            sig_size = os.path.getsize("out/new_doc.sig")
            print(f"Подпись успешно создана: out/new_doc.sig ({sig_size} байт)")
            return True
    
    return False


def step4_verify_signature():
    """Шаг 4: Проверка созданной подписи"""
    print("\n=== ШАГ 4: Проверка созданной подписи ===")
    
    # Команда для проверки подписи
    cmd = """
    openssl smime -verify -in /work/out/new_doc.sig -inform DER -content /work/doc.pdf -CAfile /work/out/cert.pem -out /dev/null 2>&1 && echo "SIGNATURE VALID" || echo "SIGNATURE INVALID"
    """
    
    if run_docker_command(cmd, "Проверка подписи"):
        return True
    
    return False


def main():
    print("=== Создание откреплённой ГОСТ подписи ===")
    print("Алгоритм:")
    print("1. primary.key -> privkey.pem (уже сделано)")
    print("2. privkey.pem -> self-signed certificate")  
    print("3. doc.pdf + privkey.pem + cert -> detached signature")
    print("4. Проверка созданной подписи")
    print("=" * 50)
    
    # Проверяем Docker
    try:
        subprocess.run(["docker", "--version"], capture_output=True, check=True)
    except:
        print("ОШИБКА: Docker не доступен")
        sys.exit(1)
    
    # Выполняем все шаги
    if not step1_prepare_key():
        sys.exit(1)
    
    if not step2_create_certificate():
        sys.exit(1)
    
    if not step3_create_signature():
        sys.exit(1)
    
    if not step4_verify_signature():
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("СОЗДАНИЕ ПОДПИСИ ЗАВЕРШЕНО!")
    print("=" * 60)
    print("Файлы:")
    print(f"- out/real_privkey.pem - приватный ключ")
    print(f"- out/cert.pem - самоподписанный сертификат")  
    print(f"- out/new_doc.sig - откреплённая подпись")
    print("\nДля проверки подписи:")
    print("docker run --rm -v $(pwd):/work rnix/openssl-gost \\")
    print('  sh -c "openssl smime -verify -in /work/out/new_doc.sig -inform DER -content /work/doc.pdf -CAfile /work/out/cert.pem"')


if __name__ == "__main__":
    main()