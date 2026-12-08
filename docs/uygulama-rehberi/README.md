# Ro tema denetimi

`ro-tema-denetim.py`, bir uygulamanın kaynak klasöründe temadan okunması gereken sabit değerleri ve yasaklı
yöntemleri bulur.

Hata sayılanlar:

- QML/JS/C++ içinde sabit renk (`#RRGGBB`, `Qt.rgba(sayı, ...)`, `QColor("#...")`, `QColor(sayı, sayı, sayı)`)
- `.qss` stil dosyası ve `setStyleSheet` / `-stylesheet`
- Kvantum, Klassy, `LD_PRELOAD`, `QML2_IMPORT_PATH` / `QML_IMPORT_PATH` ile bileşen değiştirme
- kullanıcı ayar dosyasına yazma (`kdeglobals`, `kwinrc`, `kwinrulesrc` ... için `kwriteconfig`)
- sabit ev dizini yolu (`/home/<ad>/`)

Uyarı sayılan: QML'de sayı olarak yazılmış köşe (`radius: 12`).

## Çalıştırma

```sh
python3 docs/uygulama-rehberi/ro-tema-denetim.py KAYNAK_KLASORU
```

`--ozet` yalnız dosya başına sayıları gösterir, `--uyari-hata` uyarıları da hata sayar.
Uygulamaların CI dosyaları betiği `https://raw.githubusercontent.com/Project-Ro-ASD/Ro-Theme/main/docs/uygulama-rehberi/ro-tema-denetim.py` adresinden indirir.
Rehberin kendisi Ro-Theme-Docs reposunda (docs/uygulama-rehberi/).
