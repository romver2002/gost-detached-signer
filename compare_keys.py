#!/usr/bin/env python3
"""
Сравнение отпечатков SHA256 двух открытых ключей:
pub_from_priv.pem против pub_from_sig.pem (или pub_from_doc.pem)

Этот скрипт вычисляет и сравнивает отпечатки SHA256, чтобы определить,
соответствует ли приватный ключ (primary.key) открытому ключу из подписи (doc.sig).
"""

import os
import sys
import hashlib
import base64
import subprocess
from pathlib import Path


def read_pem_file(pem_path):
    """Прочитать и декодировать PEM-файл, чтобы получить данные DER"""
    try:
        with open(pem_path, 'r') as f:
            content = f.read()
        
        # Извлечь содержимое base64 (удалить заголовки/нижние колонтитулы PEM)
        lines = content.split('\n')
        b64_content = ''.join([line for line in lines if not line.startswith('-----')])
        
        # Декодировать base64, чтобы получить данные DER
        der_data = base64.b64decode(b64_content.strip())
        
        return der_data
        
    except Exception as e:
        print(f"Ошибка чтения {pem_path}: {e}")
        return None


def calculate_sha256_fingerprint(der_data, label):
    """Вычислить отпечаток SHA256 по данным DER"""
    if not der_data:
        return None, None
    
    sha256_hash = hashlib.sha256(der_data).hexdigest()
    fingerprint = ':'.join(sha256_hash[i:i+2] for i in range(0, len(sha256_hash), 2))
    
    print(f"{label}:")
    print(f"  DER length: {len(der_data)} bytes")
    print(f"  SHA256: {sha256_hash}")
    print(f"  Fingerprint: {fingerprint}")
    
    return sha256_hash, fingerprint


def try_openssl_fingerprint(pem_path, label):
    """Попробовать получить отпечаток с помощью OpenSSL, если доступен"""
    try:
        # Попытаться получить формат DER с помощью локального OpenSSL
        cmd = ["openssl", "pkey", "-pubin", "-in", pem_path, "-outform", "DER"]
        result = subprocess.run(cmd, capture_output=True)
        
        if result.returncode == 0:
            der_data = result.stdout
            sha256_hash = hashlib.sha256(der_data).hexdigest()
            fingerprint = ':'.join(sha256_hash[i:i+2] for i in range(0, len(sha256_hash), 2))
            
            print(f"{label} (OpenSSL):")
            print(f"  DER length: {len(der_data)} bytes")
            print(f"  SHA256: {sha256_hash}")
            print(f"  Fingerprint: {fingerprint}")
            
            return sha256_hash, fingerprint
        
    except Exception as e:
        pass
    
    return None, None


def main():
    print("=== Сравнение отпечатков открытых ключей ===")
    
    # Определить пути
    pub_from_priv = "out/pub_from_priv.pem"
    pub_from_sig_options = ["certs/pub_from_sig.pem", "certs/pub_from_doc.pem"]
    
    # Найти, какой файл pub_from_sig существует
    pub_from_sig = None
    for option in pub_from_sig_options:
        if os.path.exists(option):
            pub_from_sig = option
            break
    
    if not os.path.exists(pub_from_priv):
        print(f"ОШИБКА: {pub_from_priv} не найден")
        print("Выполните: python simple_gost_chain.py")
        sys.exit(1)
    
    if not pub_from_sig:
        print(f"ОШИБКА: Ни {pub_from_sig_options[0]} ни {pub_from_sig_options[1]} не найдены")
        print("Выполните: python sig_to_pubkey.py doc.sig")
        sys.exit(1)
    
    print(f"Сравнение:")
    print(f"  Ключ 1: {pub_from_priv}")
    print(f"  Ключ 2: {pub_from_sig}")
    print("=" * 50)
    
    # Метод 1: Ручной разбор PEM
    print("МЕТОД 1: Ручной разбор PEM")
    
    der1 = read_pem_file(pub_from_priv)
    hash1, fp1 = calculate_sha256_fingerprint(der1, "pub_from_priv.pem")
    
    der2 = read_pem_file(pub_from_sig)
    hash2, fp2 = calculate_sha256_fingerprint(der2, os.path.basename(pub_from_sig))
    
    print()
    
    # Метод 2: Попробовать OpenSSL, если доступен
    print("МЕТОД 2: OpenSSL (если доступен)")
    
    hash1_ssl, fp1_ssl = try_openssl_fingerprint(pub_from_priv, "pub_from_priv.pem")
    hash2_ssl, fp2_ssl = try_openssl_fingerprint(pub_from_sig, os.path.basename(pub_from_sig))
    
    if not hash1_ssl:
        print("OpenSSL недоступен или не поддерживает ГОСТ — используем ручной метод")
    
    print()
    print("=" * 60)
    print("РЕЗУЛЬТАТЫ СРАВНЕНИЯ:")
    print("=" * 60)
    
    # Сравнить хэши
    if hash1 and hash2:
        print(f"pub_from_priv.pem:     {fp1}")
        print(f"{os.path.basename(pub_from_sig):19}: {fp2}")
        print()
        
        if hash1 == hash2:
            print("СОВПАДЕНИЕ: Отпечатки ИДЕНТИЧНЫ!")
            print("РЕЗУЛЬТАТ: Приватный ключ (primary.key) соответствует открытому ключу из подписи (doc.sig)")
            print("ВЫВОД: primary.key использовался для создания электронной подписи")
        else:
            print("НЕ СОВПАДАЕТ: Отпечатки РАЗНЫЕ!")
            print("РЕЗУЛЬТАТ: Приватный ключ (primary.key) НЕ соответствует подписи (doc.sig)")
            print("ВЫВОД: Это разные пары ключей")
        
        print()
        print("ТЕХНИЧЕСКИЕ ДЕТАЛИ:")
        print(f"Хэш 1 (приватный): {hash1}")
        print(f"Хэш 2 (из подписи):  {hash2}")
        
        # Также вывести результаты OpenSSL, если доступны
        if hash1_ssl and hash2_ssl:
            print()
            print("Проверка OpenSSL:")
            if hash1_ssl == hash2_ssl:
                print("OpenSSL подтверждает: СОВПАДЕНИЕ")
            else:
                print("OpenSSL подтверждает: НЕ СОВПАДАЕТ")
    
    print("=" * 60)


if __name__ == "__main__":
    main()