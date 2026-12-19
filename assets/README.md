# Görsel varlıklar

| Yol | Kullanım |
|---|---|
| `wallpapers/RoDark/`, `wallpapers/RoLight/` | KDE duvar kâğıdı paketleri (1920x1080 ve 3840x2160); global temalar bunları seçer |
| `wallpapers/dark.jpg`, `light.jpg` | `/usr/share/ro-theme/wallpapers/` altına kurulan tek dosyalık kopyalar |
| `wallpapers/loginv2.jpg` | Eski giriş ekranı arka planı (yedek); `/usr/share/ro-theme/wallpapers/login.jpg` olarak kurulur. Giriş ekranı artık `RoIsikSeritleri2` sahne paketini kullanır |
| `brand/roasd-logo.png` | Ro-ASD logosu; GRUB simgeleri `scripts/make-grub-assets.py` ile bundan üretilir |
| `brand/ro-asd-mark.svg`, `ro-asd-mark-white.svg` | Yazısız işaret (halkalar), renkli (#41548D) ve beyaz; şeffaf, kare SVG |
| `brand/ro-asd-logo-light.svg`, `ro-asd-logo-dark.svg` | Tam logo; açık zemin için gri yazı (#B1B1B1), koyu zemin için beyaz yazı. Halkalar #41548D |

Aynı içerikli görseller kurulumda hardlink ile birleştirilir; paket boyutu artmaz.
Lisans: CC-BY-SA-4.0 (`LICENSES/ASSETS.md`).
