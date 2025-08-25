# ГОСТ Криптографические Инструменты

## Назначение

Готовая среда для работы с ГОСТ криптографией:

### АНАЛИЗ КЛЮЧЕЙ (Python скрипты):
- `simple_gost_chain.py` - конвертация `primary.key → privkey.pem → pub_from_priv.pem → SHA256`
- `sig_to_pubkey.py` - извлечение `doc.sig → cert_from_sig.pem → pub_from_sig.pem → SHA256`
- `compare_keys.py` - сравнение SHA256 отпечатков двух ключей

### СОЗДАНИЕ ПОДПИСЕЙ (BAT файлы):
- `create_gost_signature.bat` - **полный процесс создания ГОСТ подписи**
- Создаёт новый ГОСТ ключ → сертификат → подпись → проверка

### Docker команды (для продвинутых пользователей):
- работа с OpenSSL+GOST engine (rnix/openssl-gost)
- ручные операции с ключами и сертификатами

## Требования

- **Python 3.12+** (любая версия)
- **Docker** (для работы с ГОСТ алгоритмами)
- **Docker Compose** (для некоторых команд)

## Быстрый старт

### СОЗДАНИЕ ГОСТ ПОДПИСИ (самый простой способ):

**Один клик для создания всей криптографической цепочки:**
```batch
# Запустите в PowerShell или CMD:
.\create_gost_signature.bat

# Результат:
# ✓ out/real_privkey.pem - ГОСТ приватный ключ
# ✓ out/self_signed_cert.pem - самоподписанный сертификат
# ✓ out/new_signature.sig - цифровая подпись документа doc.pdf
# ✓ out/extracted_document.pdf - проверенный документ
```

### АНАЛИЗ СУЩЕСТВУЮЩИХ КЛЮЧЕЙ:

#### 1. Подготовка Docker (один раз):
```bash
# Переходим в директорию проекта
cd "C:/Users/Roman/Desktop/tech task/task2"

# Подготавливаем Docker образы
docker pull rnix/openssl-gost
docker pull alpine/openssl
docker compose build
```

#### 2. Обработка приватного ключа (primary.key):
```bash
# РЕКОМЕНДУЕМЫЙ СПОСОБ - Python скрипт:
python simple_gost_chain.py "containers/zverev/dir.000/primary.key"

# Результат:
# - out/privkey.pem - приватный ключ PEM
# - out/pub_from_priv.pem - публичный ключ PEM  
# - SHA256: 31:e4:4e:ef:05:07:f9:65:05:5d:0c:3b:ed:46:61:67:4e:ed:8c:b6:8e:d7:6e:63:a4:61:c5:d6:76:42:90:5a
```

#### 3. Обработка цифровой подписи (doc.sig):
```bash
# РЕКОМЕНДУЕМЫЙ СПОСОБ - Python скрипт:
python sig_to_pubkey.py doc.sig

# Результат:
# - certs/cert_from_doc.pem - сертификат (5615 байт)
# - certs/pub_from_doc.pem - публичный ключ (195 байт)
# - SHA256: b1:d4:6f:6d:23:14:7c:b3:8e:09:06:87:38:2d:e2:5d:6b:7d:69:a0:d6:a5:3b:5d:81:5b:d8:e1:ee:4d:3d:7f
```

## Структура проекта

```
task2/
├── README.md                           # Данная инструкция
├── 
├── ОСНОВНЫЕ ИНСТРУМЕНТЫ:
├── create_gost_signature.bat          # СОЗДАНИЕ ПОДПИСИ (один клик)
├── 
├── PYTHON СКРИПТЫ (АНАЛИЗ):
├── simple_gost_chain.py               # primary.key → privkey.pem → pub_from_priv.pem
├── sig_to_pubkey.py                   # doc.sig → cert → pub_from_sig.pem  
├── compare_keys.py                    # Сравнение SHA256 отпечатков
├── 
├── ДОКУМЕНТАЦИЯ:
├── signature_creation_commands.txt    # Подробные команды создания подписи
├── pub_from_priv.txt                  # Описание обработки primary.key
├── pub_from_sig.txt                   # Описание обработки doc.sig
├── 
├── DOCKER СРЕДА:
├── docker-compose.yml                 # Docker конфигурация
├── Dockerfile.crypto                  # Образ с ГОСТ поддержкой
├── 
├── ВХОДНЫЕ ДАННЫЕ:
├── containers/zverev/dir.000/          
│   ├── primary.key                    # ГОСТ приватный ключ (КриптоПро)
│   ├── header.key, masks.key, name.key
├── doc.sig                            # Цифровая подпись PKCS#7  
├── doc.pdf                            # Подписанный документ (121,585 байт)
├── 
├── РЕЗУЛЬТАТЫ:
├── out/                               # Результаты создания/анализа
│   ├── real_privkey.pem              # Новый ГОСТ приватный ключ (152 байта)
│   ├── self_signed_cert.pem          # Самоподписанный сертификат (700 байт)
│   ├── new_signature.sig             # Цифровая подпись (122,605 байт)
│   ├── extracted_document.pdf        # Проверенный документ
│   ├── privkey.pem                   # Конвертированный primary.key
│   └── pub_from_priv.pem             # Публичный ключ из primary.key
├── certs/                             # Результаты анализа doc.sig
│   ├── cert_from_sig.pem             # Сертификат из подписи
│   └── pub_from_sig.pem              # Публичный ключ из сертификата
```

## Ожидаемые результаты

### BAT файл `create_gost_signature.bat`:
```
============================================
CREATING GOST SIGNATURE - COMPLETE PROCESS
============================================

Step 1: Creating GOST private key...
Private key created
-rw-r--r-- 1 root root 152 Aug 25 00:13 /work/out/real_privkey.pem

Step 2: Creating self-signed certificate...
Certificate created
-rw-r--r-- 1 root root 700 Aug 25 00:13 /work/out/self_signed_cert.pem

Step 3: Creating GOST signature...
Signature created
-rw-r--r-- 1 root root 122605 Aug 25 00:13 /work/out/new_signature.sig

Step 4: Verifying signature...
VERIFICATION: SUCCESS
-rw-r--r-- 1 root root 121585 Aug 25 00:13 /work/out/extracted_document.pdf

============================================
FINAL RESULTS
============================================
✓ Private key: out\real_privkey.pem
✓ Certificate: out\self_signed_cert.pem
✓ Signature: out\new_signature.sig
✓ Extracted document: out\extracted_document.pdf

GOST signature creation complete!
```

## Устранение проблем

### BAT файл не запускается:

**"create_gost_signature.bat не найден"**
```batch
# Убедитесь что находитесь в правильной директории:
dir create_gost_signature.bat
cd "C:\Users\Roman\Desktop\tech task\task2"
```

**"Docker не запускается"**
```batch
# Проверьте Docker:
docker --version
docker info

# Скачайте образ:
docker pull rnix/openssl-gost
```

**"Ошибка PowerShell с путями"**
```batch
# Используйте CMD instead of PowerShell:
cmd
cd "C:\Users\Roman\Desktop\tech task\task2"
create_gost_signature.bat
```

### Python ошибки:

**"python: command not found"**
```bash
# Попробуйте:
python3 simple_gost_chain.py "containers/zverev/dir.000/primary.key"
py simple_gost_chain.py "containers/zverev/dir.000/primary.key"  
& C:/msys64/mingw64/bin/python.exe simple_gost_chain.py "containers/zverev/dir.000/primary.key"
```

При возникновении проблем:
1. **Для создания подписи: используйте `create_gost_signature.bat`** - самый простой способ
2. **Для анализа ключей: используйте Python скрипты** - они проще в использовании  
3. Проверьте что все требования установлены
4. Убедитесь что находитесь в правильной директории  
5. Проверьте что Docker запущен и доступен

## Дополнительная документация

- `signature_creation_commands.txt` - **подробные команды создания ГОСТ подписи**
- `pub_from_priv.txt` - подробное описание работы с primary.key
- `pub_from_sig.txt` - подробное описание работы с doc.sig
- Исходный код скриптов содержит детальные комментарии

## Итоги проекта:

### СОЗДАННЫЕ ИНСТРУМЕНТЫ:
1. **`create_gost_signature.bat`** - создание ГОСТ подписи одним кликом
2. **Python скрипты** - анализ существующих ключей и подписей  
3. **Docker среда** - полная поддержка ГОСТ алгоритмов

### АНАЛИЗ СУЩЕСТВУЮЩИХ ДАННЫХ:
- **primary.key → pub_from_priv.pem**: `31:e4:4e:ef:05:07:f9:65:05:5d:0c:3b:ed:46:61:67:4e:ed:8c:b6:8e:d7:6e:63:a4:61:c5:d6:76:42:90:5a`
- **doc.sig → pub_from_doc.pem**: `b1:d4:6f:6d:23:14:7c:b3:8e:09:06:87:38:2d:e2:5d:6b:7d:69:a0:d6:a5:3b:5d:81:5b:d8:e1:ee:4d:3d:7f`
- **Вывод:** Ключи НЕ связаны (разные SHA256 отпечатки)

### СОЗДАНИЕ НОВЫХ ПОДПИСЕЙ:
- **Новый ГОСТ ключ:** `out/real_privkey.pem` (152 байта)
- **Сертификат:** `out/self_signed_cert.pem` (700 байт)  
- **Подпись документа:** `out/new_signature.sig` (122,605 байт)
- **Проверка:** Подпись валидна, документ извлечён корректно