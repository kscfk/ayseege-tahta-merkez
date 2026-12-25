#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Proje / Uygulama : Akıllı Tahta Teneffüs Kilidi (Pardus ETAP & Windows)
Okul             : Beyoğlu / Ayşe Ege Mesleki ve Teknik Anadolu Lisesi - Bilişim Teknolojileri Alanı
Telif Hakkı      : © 2026 Teknolog Yazılım (Bilişim Teknolojileri Alanı Yazılım Ekibi)
"""
import getpass
import base64
import math
import struct
import wave
import hashlib
import json
import os
import re
import ssl
import threading
import socket
import urllib.parse
import urllib.error
import urllib.request
import shutil
import signal
import subprocess
import sys
import tempfile
import time as _time
from datetime import datetime, time, timedelta
from email.utils import parsedate_to_datetime
try:
    import fcntl
except ImportError:
    fcntl = None
try:
    import tkinter as tk
except ImportError:
    tk = None
try:
    from PIL import Image, ImageSequence
except ImportError:
    Image = None
    ImageSequence = None
try:
    from PIL import ImageTk
    PIL_MEVCUT = (Image is not None and ImageSequence is not None)
except ImportError:
    ImageTk = None
    PIL_MEVCUT = False
# ==============================================================================
# SABİTLER VE VARSAYILAN AYARLAR
# ==============================================================================
SURUM = "19.49"
OKUL_ADI = "AYŞE EGE MESLEKİ VE TEKNİK ANADOLU LİSESİ"
BOLUM_ADI = "BİLİŞİM TEKNOLOJİLERİ ALANI"
TELIF_METNI = "Teknolog Yazılım (Bilişim Teknolojileri Alanı Yazılım Ekibi)  •  Beyoğlu / Ayşe Ege MTAL"
# Varsayılan yönetici şifresi tuzlu SHA-256 özeti (bil5434aege)
SIFRE_TUZ = "AEGE_MTAL_BT_2026_SALT:"
VARSAYILAN_SIFRE_HASH = "460cb5cac30a73f7073c0c9df6090dddde93bc177887531b8e950431ccb17c89"
# Mesai dışı (açılış öncesi / kapanış sonrası / hafta sonu) Etap Yetkili şifresi özeti (etap+pardus!)
VARSAYILAN_ETAP_YETKILI_HASH = "823b3d422f71357d43eb671a2100139c139d334711f9b4bfb8e1936a1584a1c3"
SINIF_GIRIS_SIFRE_HASH = "302ccde0bea3bbdab349cd5ca97f3ee0c7e943f0817ba67c414aa0b3c5f96a6c"  # bilbil (tek seferlik öğle arası sınıf tanımlama)
SINIF_GIRIS_BASLANGIC = datetime(2026, 12, 8, 13, 15, 0)
SINIF_GIRIS_BITIS = datetime(2026, 12, 8, 13, 40, 0)
KLASOR = os.path.dirname(os.path.abspath(__file__))
OKUL_LOGO_YOLU = os.path.join(KLASOR, "okul_logo.png")
BOLUM_LOGO_YOLU = os.path.join(KLASOR, "bolum_logo.png")
BAYRAK_GIF_YOLU = os.path.join(KLASOR, "turk_bayragi.gif")
TEMALAR = {
    "Obsidyen Koyu": {
        "BG_ANA": "#05070D", "BG_KART": "#0C1220", "BG_GIRIS": "#162033",
        "BG_SOZ": "#0A0F1C", "BG_BILMECE": "#0D1526", "KENAR": "#26354D",
        "VURGU": "#38BDF8", "KIRMIZI": "#DC2626", "YESIL": "#22C55E",
        "ALTIN": "#F59E0B", "METIN": "#F8FAFC", "ALT_METIN": "#94A3B8",
    },
    "Gece Laciverti": {
        "BG_ANA": "#071326", "BG_KART": "#0E203D", "BG_GIRIS": "#173057",
        "BG_SOZ": "#0B1931", "BG_BILMECE": "#102445", "KENAR": "#2B4C7E",
        "VURGU": "#60A5FA", "KIRMIZI": "#EF4444", "YESIL": "#22C55E",
        "ALTIN": "#FBBF24", "METIN": "#F8FAFC", "ALT_METIN": "#93C5FD",
    },
    "Zümrüt Koyu": {
        "BG_ANA": "#041411", "BG_KART": "#0A241E", "BG_GIRIS": "#12382F",
        "BG_SOZ": "#071B17", "BG_BILMECE": "#0D2B24", "KENAR": "#1F574A",
        "VURGU": "#34D399", "KIRMIZI": "#EF4444", "YESIL": "#22C55E",
        "ALTIN": "#F59E0B", "METIN": "#F0FDF4", "ALT_METIN": "#86EFAC",
    },
    "Bordo Kurumsal": {
        "BG_ANA": "#14060A", "BG_KART": "#230B12", "BG_GIRIS": "#36121C",
        "BG_SOZ": "#1B080E", "BG_BILMECE": "#290D16", "KENAR": "#5E1F31",
        "VURGU": "#F59E0B", "KIRMIZI": "#E11D48", "YESIL": "#22C55E",
        "ALTIN": "#FBBF24", "METIN": "#FFF1F2", "ALT_METIN": "#FDA4AF",
    },
    "Safir Mavi": {
        "BG_ANA": "#061024", "BG_KART": "#0C1C3D", "BG_GIRIS": "#152D5C",
        "BG_SOZ": "#091630", "BG_BILMECE": "#0E224A", "KENAR": "#254680",
        "VURGU": "#38BDF8", "KIRMIZI": "#F43F5E", "YESIL": "#10B981",
        "ALTIN": "#FBBF24", "METIN": "#F0F9FF", "ALT_METIN": "#7DD3FC",
    },
    "Kehribar Toprak": {
        "BG_ANA": "#140D05", "BG_KART": "#241709", "BG_GIRIS": "#38240E",
        "BG_SOZ": "#1A1107", "BG_BILMECE": "#2B1C0B", "KENAR": "#613E18",
        "VURGU": "#FBBF24", "KIRMIZI": "#DC2626", "YESIL": "#22C55E",
        "ALTIN": "#F59E0B", "METIN": "#FFFBEB", "ALT_METIN": "#FCD34D",
    },
    "Mor Teknoloji": {
        "BG_ANA": "#0E071D", "BG_KART": "#1A0D33", "BG_GIRIS": "#29154F",
        "BG_SOZ": "#130926", "BG_BILMECE": "#1F103D", "KENAR": "#462682",
        "VURGU": "#A78BFA", "KIRMIZI": "#F43F5E", "YESIL": "#34D399",
        "ALTIN": "#FBBF24", "METIN": "#F5F3FF", "ALT_METIN": "#C4B5FD",
    },
    "Kutup Aydınlık": {
        "BG_ANA": "#E2E8F0", "BG_KART": "#F8FAFC", "BG_GIRIS": "#E2E8F0",
        "BG_SOZ": "#F1F5F9", "BG_BILMECE": "#EEF2FF", "KENAR": "#94A3B8",
        "VURGU": "#0284C7", "KIRMIZI": "#DC2626", "YESIL": "#16A34A",
        "ALTIN": "#D97706", "METIN": "#0F172A", "ALT_METIN": "#475569",
    },
}
VARSAYILAN_DERSLER = [
    ["08:30", "09:10", "1. Ders"],
    ["09:25", "10:05", "2. Ders"],
    ["10:10", "10:50", "3. Ders"],
    ["11:00", "11:40", "4. Ders"],
    ["11:45", "12:25", "5. Ders"],
    ["12:35", "13:15", "6. Ders"],
    ["13:40", "14:20", "7. Ders"],
    ["14:25", "15:05", "8. Ders"],
    ["15:15", "15:55", "9. Ders"],
    ["16:00", "16:40", "10. Ders"],
    ["16:50", "17:30", "11. Ders"],
]
VARSAYILAN_AYARLAR = {
    "yonetici_sifre_hash": VARSAYILAN_SIFRE_HASH,
    "etap_yetkili_sifre_hash": VARSAYILAN_ETAP_YETKILI_HASH,
    "mesai_disi_sure_sn": 60,
    "mesai_disi_max_hak": 3,
    "sabah_acilis_izni": "08:25",
    "otomatik_acilis_aktif": False,
    "otomatik_acilis_saati": "08:29",
    "cikis_kapatma_saati": "17:30",
    "uyari_saniye": 30,
    "hafta_sonu_kilitli": False,
    # Akşam / hafta sonu bakım için kilitsiz ve kapanmadan çalışabilen yetkili oturumlar
    "yetkili_kullanicilar": ["etapadmin", "etap-yetkili", "yetkili", "root"],
    # Eğitim saatlerinde (08:25-15:55) tahtayı kullanabilecek oturumlar ("*" = tüm oturumlar)
    "egitim_kullanicilari": ["*"],
    "tema": "Obsidyen Koyu",
    "sinif_adi": "",
    "duyuru": "",
    "kayan_yazi": "",
    "kayan_yazi_konum": "alt",
    "kayan_yazi_ofset_px": 0,
    "yayin_ortami": "derste",
    "yayin_baslangic": "",
    "yayin_bitis": "",
    "yayin_bitis_modu": "tarih_saat",
    "medya_url": "",
    "medya_tipi": "",
    "medya_adi": "",
    "medya_aksiyon": "ac",
    "medya_modu": "her_zaman",
    "medya_baslangic": "",
    "medya_bitis": "",
    "medya_bitis_modu": "tarih_saat",
    "link_url": "",
    "youtube_url": "",
    "link_aciklama": "",
    "gunluk_ders_programlari": {},
    "sifre_ayni_mi": True,
    "ozel_bilmeceler": [],
    "ozel_sozler": [],
    "ozel_gunler": {},
    "silinecek_dosyalar": [],
    "duyuru_baslangic": "",
    "duyuru_bitis": "",
    "guncelleme_url": "https://raw.githubusercontent.com/kscfk/ayseege-tahta-merkez/main",
    "telemetri_url": "",
    "form_url": "https://docs.google.com/forms/d/e/1FAIpQLScs8-PCucyLR_T8hvoFCNtpCZQ5qsc0Wt44ZbboZXUC352ixw/viewform?usp=publish-editor",
    "ders_araliklari": VARSAYILAN_DERSLER,
}
ZEKA_BILMECELERI = [
    ("Bir yarışta 2. olan kişiyi geçersen kaçıncı olursun?", "2. olursun (2. sıradakinin yerini alırsın)."),
    ("Ağzı yok ama konuşur, kulağı yok ama duyar, vücudu yok ama rüzgârla canlanır. Nedir?", "Yankı."),
    ("Ne kadar çok alırsan o kadar büyüyen şey nedir?", "Çukur."),
    ("Sadece kırıldığında işe yarayan şey nedir?", "Yumurta."),
    ("Her ayın kaçında 28 gün vardır?", "Bütün aylarda (12 ayın tamamında en az 28 gün vardır)."),
    ("Islanmadan kuruyan, kurudukça ıslanan şey nedir?", "Havlu."),
    ("Adını söylediğiniz anda kaybolan şey nedir?", "Sessizlik."),
    ("Bir oda içinde 3 lamba var ve dışarıda 3 anahtar. Odaya sadece 1 kez girerek hangi anahtarın hangi lambaya ait olduğunu nasıl bulursun?", "1. anahtarı birkaç dakika açıp kapat, 2. anahtarı açık bırak. İçeride yanan 2., sönük ama sıcak olan 1., soğuk olan 3. anahtardır."),
    ("Önünde durduğunda seni gösteren ama hiç konuşmayan şey nedir?", "Ayna."),
    ("Bir baba ile oğlunun yaşları toplamı 66'dır. Babanın yaşı, oğlunun yaşının rakamlarının tersidir. Kaç yaşındadırlar?", "51 ve 15 (veya 42 ve 24 / 60 ve 06)."),
    ("Hangi soru sorulduğunda asla dürüstçe 'Evet' diyemezsin?", "'Uyuyor musun?' sorusu."),
    ("Şehirleri var ama evleri yok, dağları var ama ağaçları yok, suyu var ama balığı yok. Nedir?", "Harita."),
    ("Elektrikli bir tren kuzeye doğru 100 km/sa hızla gidiyor, rüzgâr güneye esiyor. Dumanı ne tarafa gider?", "Elektrikli trenin dumanı olmaz."),
    ("Üç elman var ve ikisini alıyorsun. Senin elinde kaç elma vardır?", "2 elma (aldığın elmalar senin elindedir)."),
    ("Bir doktor sana 3 hap veriyor ve her yarım saatte bir tane içmeni söylüyor. Tüm hapları bitirmen ne kadar sürer?", "1 saat (0., 30. ve 60. dakikalarda içilir)."),
    ("İçinde hiç su bulunmayan ama üzerinde gemilerin gezdiği yer neresidir?", "Harita."),
    ("Hangi kelime sözlükte daima 'yanlış' yazılır?", "'Yanlış' kelimesi."),
    ("Geceleri çağrılmadan gelir, gündüzleri çalınmadan kaybolur. Nedir?", "Yıldızlar."),
    ("Bir horoz çatının tam tepesine yumurtlarsa yumurta hangi tarafa yuvarlanır?", "Horozlar yumurtlamaz."),
    ("İki baba ve iki oğul balık tutmaya gider, toplam 3 balık yakalarlar ve herkes 1 balık yer. Nasıl olur?", "Dede, baba ve oğul — toplam 3 kişidirler."),
    ("Sana ait olduğu hâlde başkalarının senden daha çok kullandığı şey nedir?", "Adın."),
    ("Ağırlığı yok, gözle görülmez ama bir fıçıya konduğunda fıçıyı hafifletir. Nedir?", "Delik."),
    ("Bir salyangoz 10 metrelik kuyunun dibinde. Gündüz 3 m tırmanıp gece 2 m kayıyor. Kaç günde çıkar?", "8. günün gündüzünde (7 günde 7 m'ye ulaşır, 8. gün 3 m çıkıp kurtulur)."),
    ("Üstünde yürürsün, altında yatarsın, her gün görürsün ama hiç dokunamazsın. Nedir?", "Gölge."),
    ("Bir bilgisayarın en çok üşüdüğü an hangisidir?", "Pencereleri (Windows) açık unuttuğunda."),
    ("1 kg demir mi daha ağırdır, 1 kg pamuk mu?", "İkisi de aynı ağırlıktadır (1 kg)."),
    ("Bir sayıyı 2 ile çarpıp 10 ekledim, sonra 2'ye bölüp ilk sayıyı çıkardım. Sonuç her zaman kaç çıkar?", "Her zaman 5 çıkar."),
    ("Dünyanın etrafını dolaşır ama hep köşede kalır. Nedir?", "Posta pulu."),
    ("Gelecekten gelir ama hiçbir zaman 'bugün' olmaz. Nedir?", "Yarın."),
    ("Karanlık bir odadasın; elinde 1 kibrit, odada 1 mum, 1 gaz lambası ve 1 soba var. Önce hangisini yakarsın?", "Önce kibriti yakarsın."),
    ("İki kişi satranç oynuyor. 5 oyun yapıyorlar ve ikisi de 3'er oyun kazanıyor, beraberlik yok. Nasıl olur?", "Birbirleriyle değil, farklı rakiplerle oynamışlardır."),
    ("İçine ne koyarsan koy, asla dolmayan şey nedir?", "Elek / Süzgeç."),
    ("Anahtarları var ama hiçbir kapıyı açmaz, alanı var ama odası yok. Nedir?", "Klavye."),
    ("Gözü var ama göremez, ucu sivridir ama yazamaz. Nedir?", "İğne."),
    ("Bacakları var ama yürüyemez, sırtı var ama yatamaz. Nedir?", "Sandalye."),
    ("Ne kadar hızlı koşarsan koş asla yakalayamayacağın şey nedir?", "Kendi gölgen."),
    ("Bir kitapta 1'den 100'e kadar sayfa numaraları yazılırken 9 rakamı kaç kez kullanılır?", "20 kez (9, 19, ..., 89 ve 90'dan 99'a kadar)."),
    ("Yüzü var ama gözü yok, kolları var ama yürüyemez, durmadan çalışır. Nedir?", "Saat."),
    ("Bir ağaçta 10 kuş var. Biri uçup giderse geriye kaç kuş kalır?", "9 kuş (diğerleri korkup kaçmadıysa)."),
    ("Hem başı hem sonu olan ama ortası olmayan şey nedir?", "Halka / Çember."),
    ("Suyla yıkanınca küçülen, kullanıldıkça eriyen şey nedir?", "Sabun."),
    ("Sadece tek bir rengi vardır ama tek bir boyutu yoktur; güneşte büyür, karanlıkta kaybolur. Nedir?", "Gölge."),
    ("Bir odanın 4 köşesi var. Her köşede 1 kedi oturuyor, her kedinin karşısında 3 kedi var. Odada toplam kaç kedi vardır?", "4 kedi."),
    ("Yazın giyinir, kışın soyunur. Nedir?", "Ağaç."),
    ("Bir sayının yarısının yarısı 5 ise bu sayı kaçtır?", "20."),
    ("Hangi ayakkabı asla giyilmez?", "At nalı (veya kâğıt/resim ayakkabı)."),
    ("İki ucu var, ortası yok; ne kadar uzarsa uzasın bitmez. Nedir?", "Sayı doğrusu / Çember."),
    ("Bir çiftçinin 17 koyunu vardı, 9'u hariç hepsi kaçtı. Çiftçinin kaç koyunu kaldı?", "9 koyunu kaldı."),
    ("Hiçbir zaman sorulmaz ama hep cevaplanır. Nedir?", "Kapı zili / Telefon."),
    ("Kırıldığında ses çıkarmayan ama herkesi üzen şey nedir?", "Verilen söz / Kalp."),
    ("Bir kova suyun içine ne koyarsan kova hafifler?", "Delik."),
    ("Aynı anda hem İstanbul'da hem Ankara'da bulunabilen şey nedir?", "'A' harfi."),
    ("Beş makine 5 dakikada 5 parça üretiyorsa, 100 makine 100 parçayı kaç dakikada üretir?", "5 dakikada."),
    ("Bir nilüfer yaprağı her gün 2 katına çıkarak gölü 48 günde kaplıyor. Gölün yarısını kaçıncı günde kaplar?", "47. günde."),
    ("Hangi bardaktan su içilmez?", "Dolu olmayan (boş) bardaktan."),
    ("Dört tekerleği var, sinekleri çok sever. Nedir?", "Çöp kamyonu."),
    ("Ben giderim o gider, üstümde gölge eder. Nedir?", "Şemsiye."),
    ("İki basamaklı en büyük sayı ile en küçük sayının farkı kaçtır?", "89 (99 - 10)."),
    ("Kendi ışığı yoktur ama geceleri dünyayı aydınlatır. Nedir?", "Ay."),
    ("Hiçbir dili bilmez ama dünyadaki tüm dilleri konuşur. Nedir?", "Yankı."),
]
MEB_OZEL_GUNLER = {
    (1, 1): ("YENİ YIL", "Sağlık, başarı ve verimli bir öğrenim yılı dileriz."),
    (2, 28): ("SİVİL SAVUNMA GÜNÜ", "Bilinçli toplum, güvenli gelecek: Afetlere karşı her zaman hazırlıklı olalım."),
    (3, 8): ("8 MART DÜNYA KADINLAR GÜNÜ", "Dünyada her şey kadının eseridir. — Mustafa Kemal Atatürk"),
    (3, 12): ("12 MART İSTİKLÂL MARŞI'NIN KABULÜ", "Allah bu millete bir daha İstiklâl Marşı yazdırmasın. — Mehmet Akif Ersoy"),
    (3, 18): ("18 MART ÇANAKKALE ZAFERİ VE ŞEHİTLERİ ANMA GÜNÜ", "Çanakkale geçilmez! Aziz şehitlerimizi rahmet, minnet ve saygıyla anıyoruz."),
    (3, 21): ("NEVRUZ BAYRAMI VE ORMAN HAFTASI", "Doğayı koruyalım, geleceğe nefes olalım. Baharın gelişi kutlu olsun."),
    (3, 27): ("DÜNYA TİYATROLAR GÜNÜ", "Sanatsız kalan bir milletin hayat damarlarından biri kopmuş demektir. — Mustafa Kemal Atatürk"),
    (4, 2): ("DÜNYA OTİZM FARKINDALIK GÜNÜ", "Farkındalıkla engelleri aşar, sevgi ve anlayışla güçleniriz."),
    (4, 7): ("DÜNYA SAĞLIK GÜNÜ", "Sağlam kafa sağlam vücutta bulunur. Sağlıklı yaşam, başarılı eğitimin temelidir."),
    (4, 23): ("23 NİSAN ULUSAL EGEMENLİK VE ÇOCUK BAYRAMI", "Egemenlik, kayıtsız şartsız milletindir! 23 Nisan kutlu olsun."),
    (5, 1): ("EMEK VE DAYANIŞMA GÜNÜ", "Alın teri ve emeğin değerini bilen, üreten bir gençlik geleceğimizin teminatıdır."),
    (5, 19): ("19 MAYIS ATATÜRK'Ü ANMA, GENÇLİK VE SPOR BAYRAMI", "Bütün ümidim gençliktedir! — Mustafa Kemal Atatürk"),
    (5, 29): ("İSTANBUL'UN FETHİ", "Fatih Sultan Mehmet ve kahraman ecdadımızı saygı ve rahmetle anıyoruz."),
    (6, 5): ("DÜNYA ÇEVRE GÜNÜ", "Temiz bir çevre, yaşanabilir bir gelecek için doğamızı koruyalım."),
    (7, 15): ("15 TEMMUZ DEMOKRASİ VE MİLLÎ BİRLİK GÜNÜ", "Millî iradeye sahip çıkan aziz şehitlerimizi rahmet ve minnetle anıyoruz."),
    (8, 30): ("30 AĞUSTOS ZAFER BAYRAMI", "Büyük Zafer'in gururuyla Başkomutan Gazi Mustafa Kemal Atatürk ve kahramanlarımızı saygıyla anıyoruz."),
    (9, 19): ("GAZİLER GÜNÜ", "Vatan uğruna fedakârlık gösteren tüm gazilerimize minnet ve şükranla."),
    (9, 26): ("TÜRK DİL BAYRAMI", "Türkçe, milletimizin kalbi ve zihnidir. Dilimizi özenle koruyup geliştirelim."),
    (10, 4): ("HAYVANLARI KORUMA GÜNÜ", "Dünyayı paylaştığımız tüm canlılara merhamet ve sorumlulukla yaklaşalım."),
    (10, 29): ("29 EKİM CUMHURİYET BAYRAMI", "Cumhuriyet, fikren, ilmen, fennen, bedenen kuvvetli ve yüksek karakterli muhafızlar ister. — Mustafa Kemal Atatürk"),
    (11, 10): ("10 KASIM ATATÜRK'Ü ANMA GÜNÜ", "Cumhuriyetimizin kurucusu Gazi Mustafa Kemal Atatürk'ü saygı, özlem ve minnetle anıyoruz."),
    (11, 20): ("DÜNYA ÇOCUK HAKLARI GÜNÜ", "Her çocuk sevgi, güven ve nitelikli eğitimle büyümeyi hak eder."),
    (11, 24): ("24 KASIM ÖĞRETMENLER GÜNÜ", "Öğretmenler! Yeni nesil sizin eseriniz olacaktır. — Mustafa Kemal Atatürk"),
    (12, 3): ("3 ARALIK DÜNYA ENGELLİLER GÜNÜ", "En büyük engel sevgisizliktir. Birlikte daha güçlü, erişilebilir bir toplum inşa edelim."),
    (12, 5): ("TÜRK KADININA SEÇME VE SEÇİLME HAKKI VERİLİŞİ", "Eşit haklar ve güçlü demokrasi yolunda tarihî bir dönüm noktası."),
    (12, 10): ("DÜNYA İNSAN HAKLARI GÜNÜ", "İnsan onuruna saygı, adalet ve eşitlik ortak geleceğimizin güvencesidir."),
    (12, 27): ("MEHMET AKİF ERSOY'U ANMA GÜNÜ", "Millî şairimiz Mehmet Akif Ersoy'u rahmet, saygı ve minnetle anıyoruz."),
}
MEB_OZEL_HAFTALAR = [
    (1, 7, 13, "ENERJİ TASARRUFU HAFTASI", "Enerjiyi verimli kullanmak geleceğimize sahip çıkmaktır."),
    (3, 1, 7, "YEŞİLAY HAFTASI", "Sağlıklı yaşam ve bağımsız gelecek için her türlü bağımlılıktan uzak duralım."),
    (3, 25, 31, "KÜTÜPHANELER HAFTASI", "Kitap, insanın zihnini aydınlatan en sadık yol arkadaşıdır."),
    (5, 1, 7, "BİLİŞİM HAFTASI", "Teknolojiyi sadece tüketen değil, bilinçli ve etik biçimde üreten bir gençlik yetiştiriyoruz."),
    (5, 10, 16, "ENGELLİLER HAFTASI", "Empati ve dayanışmayla engelleri birlikte aşalım."),
    (10, 29, 31, "KIZILAY HAFTASI", "İyilik ve dayanışma paylaştıkça büyür."),
    (11, 1, 4, "KIZILAY HAFTASI", "İyilik ve dayanışma paylaştıkça büyür."),
    (12, 12, 18, "TUTUM, YATIRIM VE TÜRK MALLARI HAFTASI", "Üretmek, tasarruf etmek ve yerli değerlerimize sahip çıkmak ülkemizi güçlendirir."),
]
EGITIM_SOZLERI = [
    ("Eğitimdir ki bir milleti ya hür, bağımsız, şanlı, yüksek bir topluluk hâlinde yaşatır; ya da esaret ve sefalete terk eder.", "Mustafa Kemal Atatürk"),
    ("Hayatta en hakiki mürşit ilimdir, fendir.", "Mustafa Kemal Atatürk"),
    ("Yalnız tek bir şeye ihtiyacımız vardır: Çalışkan olmak.", "Mustafa Kemal Atatürk"),
    ("Vatanını en çok seven, görevini en iyi yapandır.", "Mustafa Kemal Atatürk"),
    ("İlim ilim bilmektir, ilim kendin bilmektir.", "Yunus Emre"),
    ("Bana bir harf öğretenin kırk yıl kölesi olurum.", "Hz. Ali"),
    ("Çok çalışmak, azim ve sabır bilimsel başarının en sağlam temelidir.", "Prof. Dr. Aziz Sancar"),
    ("Bilim ve sanat takdir edilmediği yerden göç eder.", "İbn-i Sina"),
    ("Okumak, düşünmek ve üretmek bir milletin yükseliş anahtarıdır.", "Prof. Dr. Fuat Sezgin"),
    ("Bilgi paylaşıldıkça çoğalan en kıymetli hazinedir.", "Farabi"),
    ("Matematik ve bilim, insan aklının evreni anlama dilidir.", "Ord. Prof. Dr. Cahit Arf"),
    ("Gelecek, bugün hazırlananlara aittir; her ders yeni bir ufuk açar.", "MEB Eğitim Vizyonu"),
    ("Disiplinli çalışma ve merak, mesleki ustalık ile bilimsel başarının kapısını açar.", "Bilişim Teknolojileri Alanı"),
    ("Dün zekiydim, dünyayı değiştirmek istedim; bugün bilgeyim, kendimi değiştiriyorum.", "Mevlânâ Celâleddîn-i Rûmî"),
    ("Gözlem, deney ve merak olmadan gerçek öğrenme gerçekleşmez.", "Ali Kuşçu"),
    ("Bugünün küçük adımları, yarının büyük başarılarını inşa eder.", "MEB Eğitim Vizyonu"),
    ("Erdem, değer ve eylem bütünlüğüyle yetişen gençlik yarının güvencesidir.", "Türkiye Yüzyılı Maarif Modeli"),
    ("Bilgiyi ahlakla, beceriyi sorumlulukla birleştirmek gerçek başarının temelidir.", "Türkiye Yüzyılı Maarif Modeli"),
    ("Eline, beline, diline sahip ol; işini sağlam yap, sözünde dur.", "Ahi Evran"),
    ("İlimden gidilmeyen yolun sonu karanlıktır.", "Hacı Bektaş-ı Veli"),
    ("Âlemlerin en hayırlısı, insanlara en faydalı olandır.", "Kültürel Değerlerimiz"),
    ("Zamanını iyi yöneten, geleceğini kendi elleriyle şekillendirir.", "MEB Eğitim Vizyonu"),
    ("Teknolojiyi bilinçli, etik ve üretken biçimde kullanmak çağımızın en önemli sorumluluğudur.", "Bilişim Teknolojileri Alanı"),
    ("Bir işi sevgi ve özenle yapmak, ustalığın ilk adımıdır.", "Ahi Evran"),
    ("Sabır, gayret ve dürüstlükle açılmayacak hiçbir kapı yoktur.", "Türk Atasözü"),
    ("Kitaplar, insanlığın ortak hafızası ve geleceğe uzanan en sağlam köprüdür.", "Prof. Dr. Fuat Sezgin"),
    ("Başarı, tesadüf değil; planlı çalışma ve kararlılığın sonucudur.", "Prof. Dr. Aziz Sancar"),
    ("Soru sormaktan çekinmeyen zihin, keşfetmeye en yakın zihindir.", "Ord. Prof. Dr. Cahit Arf"),
    ("Kendine yapılmasını istemediğini başkasına yapma; saygı ve nezaket ortak dilimizdir.", "Türkiye Yüzyılı Maarif Modeli"),
    ("Bir mum diğer bir mumu tutuşturmakla ışığından bir şey kaybetmez.", "Mevlânâ Celâleddîn-i Rûmî"),
    ("Mesleğini en iyi şekilde icra etmek, ülkeye yapılan en büyük hizmettir.", "Mesleki ve Teknik Eğitim"),
    ("Doğayı korumak, enerjiyi tasarruflu kullanmak gelecek nesillere borcumuzdur.", "Türkiye Yüzyılı Maarif Modeli"),
    ("Empati, yardımlaşma ve dayanışma güçlü bir toplumun temel taşlarıdır.", "Türkiye Yüzyılı Maarif Modeli"),
    ("Kendi dilini güzel konuşmak ve korumak, kültürüne sahip çıkmaktır.", "Karamanoğlu Mehmet Bey"),
    ("Her yeni gün, yeni bir bilgi öğrenmek ve kendini geliştirmek için bir fırsattır.", "MEB Eğitim Vizyonu"),
    ("Dürüstlük en büyük erdem, güven ise en değerli kazanımdır.", "Ahi Evran"),
    ("Hayal gücü bilgiyle birleştiğinde yenilik ve icat doğar.", "Bilişim Teknolojileri Alanı"),
    ("Başkalarının hakkına saygı göstermek, özgürlüğün en temel şartıdır.", "Türkiye Yüzyılı Maarif Modeli"),
    ("Zorluklar, azimle çalışan insanlar için birer basamaktır.", "Mehmet Akif Ersoy"),
    ("İnsan, öğrendiklerini hayata geçirdiği ölçüde olgunlaşır.", "Farabi"),
]
# ==============================================================================
# AYAR YÖNETİMİ, KULLANICI YETKİLERİ VE ZAMAN MANTIĞI
# ==============================================================================
def ayar_dosya_yolu() -> str:
    if os.name == "nt":
        ortak = r"C:\ProgramData\AkilliTahtaKilidi"
        if os.path.isdir(ortak):
            return os.path.join(ortak, "ayarlar.json")
    else:
        sistem_dizin = "/var/lib/akilli-tahta-kilidi"
        if os.path.isdir(sistem_dizin):
            return os.path.join(sistem_dizin, "ayarlar.json")
    return os.path.join(KLASOR, "ayarlar.json")
def _sinif_adi_yollari() -> list:
    if os.name == "nt":
        return [
            r"C:\ProgramData\AkilliTahtaKilidi\sinif_adi.txt",
            os.path.join(os.path.expanduser("~"), ".akilli_tahta_sinif_adi.txt"),
        ]
    return [
        "/var/tmp/akilli_tahta_sinif_adi.txt",
        os.path.join(os.path.expanduser("~"), ".config", "akilli-tahta-kilidi", "sinif_adi.txt"),
    ]
def yerel_sinif_adi_oku() -> str:
    for yol in _sinif_adi_yollari():
        if os.path.exists(yol):
            try:
                deger = open(yol, "r", encoding="utf-8").read().strip()
                if deger:
                    return deger
            except OSError:
                continue
    return ""
def yerel_sinif_adi_kaydet(sinif_adi: str) -> bool:
    temiz = (sinif_adi or "").strip()
    basarili = False
    for yol in _sinif_adi_yollari():
        try:
            os.makedirs(os.path.dirname(yol), exist_ok=True)
            with open(yol, "w", encoding="utf-8") as f:
                f.write(temiz + "\n")
            if os.name != "nt":
                try:
                    os.chmod(yol, 0o644)
                except OSError:
                    pass
            basarili = True
        except OSError:
            continue
    return basarili
def sinif_adi_normalize(ad: str) -> str:
    return re.sub(r"[\s\-_./]+", "", (ad or "").strip()).upper()
def sinif_giris_penceresi_aktif_mi(simdi_dt: datetime, ayar: dict) -> bool:
    """Sadece 8 Aralık 2026 13:15-13:40 arasında ve sınıf adı henüz girilmemişse True döner."""
    if (ayar.get("sinif_adi") or "").strip():
        return False
    return SINIF_GIRIS_BASLANGIC <= simdi_dt < SINIF_GIRIS_BITIS

GUVENLIK_ANAHTAR_TUZ = "AEGE_MTAL_HMAC_2026_FK_SECURITY_KEY_V1:"


def _meb_ssl_context(dogrula: bool = True):
    """MEB Fatih agi proxy sertifikasi ve Python 3.13+ VERIFY_X509_STRICT uyumlu SSL baglami."""
    if not dogrula:
        return ssl._create_unverified_context()
    ctx = ssl.create_default_context()
    strict_flag = getattr(ssl, "VERIFY_X509_STRICT", 0)
    if strict_flag:
        try:
            ctx.verify_flags &= ~strict_flag
        except Exception:
            pass
    return ctx

def _meb_urlopen(req, timeout=30):
    """Once standart (MEB gevsetilmis) SSL ile dener; yerel sertifika hatasinda otomatik yedek SSL'e gecer."""
    try:
        return urllib.request.urlopen(req, timeout=timeout, context=_meb_ssl_context(True))
    except (ssl.SSLError, urllib.error.URLError) as exc:
        sebep = getattr(exc, "reason", exc)
        metin = f"{exc} {sebep}".lower()
        if isinstance(sebep, ssl.SSLError) or "certificate" in metin or "ssl" in metin:
            return urllib.request.urlopen(req, timeout=timeout, context=_meb_ssl_context(False))
        raise

def uzak_veri_imza_dogrula(veri: dict) -> bool:
    """
    GitHub'dan cekilen ayarlar_merkez.json / sinif_ayarlari.json icinde
    'imza_sha256' alani varsa butunluk dogrulamasi yapar.
    Imza varsa ve uyusmuyorsa korsan/yetkisiz mudahaleye karsi dosyayi reddeder.
    """
    if not isinstance(veri, dict):
        return False
    imza = (veri.get("imza_sha256") or "").strip().lower()
    if not imza:
        # Geriye donuk uyumluluk: henuz imzalanmamis eski dosyalara izin ver
        return True
    kopya = {k: v for k, v in veri.items() if k != "imza_sha256"}
    kanonik = json.dumps(kopya, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    beklenen = hashlib.sha256((GUVENLIK_ANAHTAR_TUZ + kanonik).encode("utf-8")).hexdigest().lower()
    return imza == beklenen

def varsayilan_telemetri_url_getir(ayar: dict) -> str:
    ozel = (ayar.get("telemetri_url") or "").strip().rstrip("/")
    if ozel.startswith("http"):
        return ozel
    g_url = (ayar.get("guncelleme_url") or "https://raw.githubusercontent.com/kscfk/ayseege-tahta-merkez/main").strip().rstrip("/")
    m = re.search(r"githubusercontent\.com/([^/]+/[^/]+)", g_url)
    repo_kimlik = m.group(1).lower() if m else "kscfk/ayseege-tahta-merkez"
    kanal = "aege_tahta_" + hashlib.sha256((GUVENLIK_ANAHTAR_TUZ + repo_kimlik).encode("utf-8")).hexdigest()[:20]
    return f"https://ntfy.sh/{kanal}"

def telemetri_olay_gonder(ayar: dict, olay_tipi: str, durum: str, icerik_hash: str = "", detay: str = "", kilitli_mi: bool = False):
    sinif_ad = (ayar.get("sinif_adi") or "").strip() or yerel_sinif_adi_oku() or f"Tanimsiz-{socket.gethostname()}"
    hedef_url = varsayilan_telemetri_url_getir(ayar)
    if not hedef_url.startswith("http"):
        return
    zaman_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    imza_ham = f"{sinif_ad}|{olay_tipi}|{durum}|{icerik_hash}|{zaman_str}"
    imza = hashlib.sha256((GUVENLIK_ANAHTAR_TUZ + imza_ham).encode("utf-8")).hexdigest()[:24]
    paket = {
        "sinif": sinif_ad,
        "olay": olay_tipi,
        "durum": durum,
        "hash": icerik_hash,
        "detay": (detay or "")[:120],
        "surum": SURUM,
        "kilitli": bool(kilitli_mi),
        "ip": _yerel_ip_bul(),
        "hostname": socket.gethostname(),
        "zaman": zaman_str,
        "imza": imza,
    }
    def _gonder():
        try:
            if olay_tipi == "HEARTBEAT":
                _time.sleep(0.2 + ((abs(hash(socket.gethostname())) % 15) * 0.1))
            ctx = _meb_ssl_context(True)
            veri_bytes = json.dumps(paket, ensure_ascii=False).encode("utf-8")
            ct = "text/plain; charset=utf-8" if "ntfy.sh" in hedef_url else "application/json; charset=utf-8"
            req = urllib.request.Request(
                hedef_url,
                data=veri_bytes,
                headers={
                    "Content-Type": ct,
                    "User-Agent": f"AyseEgeTahtaTelemetri/{SURUM}",
                },
                method="POST",
            )
            with _meb_urlopen(req, timeout=10):
                pass
        except Exception:
            pass
        # Yedek kanal: ayar icinde gh_token ve gh_repo varsa canli_durum.json dosyasini dogrudan GitHub'a yazar
        try:
            gh_tok = re.sub(r"\s+", "", str(ayar.get("gh_token") or ""))
            gh_rep = str(ayar.get("gh_repo") or "").strip().strip("/")
            gh_br = str(ayar.get("gh_branch") or "main").strip() or "main"
            if gh_tok and gh_rep:
                api_u = f"https://api.github.com/repos/{gh_rep}/contents/canli_durum.json"
                ctx_g = _meb_ssl_context(True)
                mevcut_sha = None
                mevcut_kayitlar = {}
                try:
                    req_g = urllib.request.Request(
                        f"{api_u}?ref={urllib.parse.quote(gh_br)}",
                        headers={
                            "Accept": "application/vnd.github+json",
                            "Authorization": f"Bearer {gh_tok}",
                            "User-Agent": f"AyseEgeTahtaTelemetri/{SURUM}",
                        },
                    )
                    with _meb_urlopen(req_g, timeout=10) as rg:
                        dg = json.loads(rg.read().decode("utf-8"))
                    if isinstance(dg, dict):
                        mevcut_sha = dg.get("sha")
                        if dg.get("content"):
                            raw_ic = json.loads(base64.b64decode(dg["content"]).decode("utf-8"))
                            if isinstance(raw_ic, dict) and isinstance(raw_ic.get("kayitlar"), dict):
                                mevcut_kayitlar = raw_ic["kayitlar"]
                except Exception:
                    pass
                mevcut_kayitlar[sinif_adi_normalize(sinif_ad)] = paket
                body_bytes = json.dumps({"kayitlar": mevcut_kayitlar}, ensure_ascii=False, indent=2).encode("utf-8")
                put_payload = {
                    "message": f"Canli durum: {sinif_ad}",
                    "content": base64.b64encode(body_bytes).decode("ascii"),
                    "branch": gh_br,
                }
                if mevcut_sha:
                    put_payload["sha"] = mevcut_sha
                req_p = urllib.request.Request(
                    api_u,
                    data=json.dumps(put_payload).encode("utf-8"),
                    headers={
                        "Accept": "application/vnd.github+json",
                        "Authorization": f"Bearer {gh_tok}",
                        "Content-Type": "application/json; charset=utf-8",
                        "User-Agent": f"AyseEgeTahtaTelemetri/{SURUM}",
                    },
                    method="PUT",
                )
                with _meb_urlopen(req_p, timeout=10):
                    pass
        except Exception:
            pass
    threading.Thread(target=_gonder, daemon=True).start()
def merkez_ayarlari_uygula(temel_ayar: dict, merkez_veri: dict) -> dict:
    """GitHub ayarlar_merkez.json içindeki genel okul ayarlarını temel ayarların üzerine uygular."""
    sonuc = dict(temel_ayar)
    if not isinstance(merkez_veri, dict) or not merkez_veri:
        return sonuc
    izinli_genel = (
        "sabah_acilis_izni", "otomatik_acilis_aktif", "otomatik_acilis_saati",
        "cikis_kapatma_saati", "uyari_saniye", "hafta_sonu_kilitli",
        "tema", "duyuru", "duyuru_baslangic", "duyuru_bitis", "kayan_yazi",
        "kayan_yazi_konum", "kayan_yazi_ofset_px", "yayin_ortami", "yayin_baslangic", "yayin_bitis", "yayin_bitis_modu", "medya_url", "medya_tipi", "medya_adi", "medya_aksiyon", "medya_modu", "medya_baslangic", "medya_bitis", "medya_bitis_modu", "link_url", "youtube_url", "link_aciklama", "gunluk_ders_programlari", "sifre_ayni_mi",
        "ozel_bilmeceler", "ozel_sozler", "ozel_gunler", "silinecek_dosyalar",
        "form_url", "telemetri_url", "yeniden_tetikle_id", "ders_araliklari", "yetkili_kullanicilar", "egitim_kullanicilari"
    )
    for alan in izinli_genel:
        if alan in merkez_veri and merkez_veri[alan] not in (None, ""):
            if alan == "tema" and merkez_veri[alan] not in TEMALAR:
                continue
            if alan == "ders_araliklari":
                if isinstance(merkez_veri[alan], list) and len(merkez_veri[alan]) > 0:
                    sonuc[alan] = merkez_veri[alan]
            else:
                sonuc[alan] = merkez_veri[alan]
    # Eğer merkezde duyuru veya kayan_yazi özellikle boş string olarak temizlendiyse onu da yansıt
    for temizlenebilir in ("duyuru", "duyuru_baslangic", "duyuru_bitis", "kayan_yazi"):
        if temizlenebilir in merkez_veri and isinstance(merkez_veri[temizlenebilir], str):
            sonuc[temizlenebilir] = merkez_veri[temizlenebilir]
    return sonuc
def sinif_kurallari_uygula(temel_ayar: dict, sinif_veri: dict) -> dict:
    """GitHub sinif_ayarlari.json içindeki kurallardan bu tahtanın sınıfına uyanları uygular."""
    sonuc = dict(temel_ayar)
    sonuc["kilit_pasif"] = False
    sinif_norm = sinif_adi_normalize(temel_ayar.get("sinif_adi", ""))
    if not sinif_norm or not isinstance(sinif_veri, dict):
        return sonuc
    kurallar = sinif_veri.get("kurallar", [])
    if not isinstance(kurallar, list):
        return sonuc
    izinli_alanlar = (
        "duyuru", "duyuru_baslangic", "duyuru_bitis", "kayan_yazi", "kayan_yazi_konum",
        "kayan_yazi_ofset_px", "yayin_ortami", "yayin_baslangic", "yayin_bitis", "yayin_bitis_modu",
        "medya_url", "medya_tipi", "medya_adi", "medya_aksiyon", "medya_modu", "medya_baslangic", "medya_bitis", "medya_bitis_modu", "link_url", "youtube_url", "link_aciklama", "uyari_saniye",
        "ders_araliklari", "gunluk_ders_programlari", "cikis_kapatma_saati", "sabah_acilis_izni",
        "hafta_sonu_kilitli", "tema", "kilit_pasif", "yeniden_tetikle_id", "uzak_komut", "uzak_komut_id",
        "kilit_modu", "kilit_modu_baslangic", "kilit_modu_bitis",
        "tekrar_tipi", "tekrar_gunler", "gunluk_bas_saat", "gunluk_bit_saat",
        "medya_tekrar_tipi", "medya_tekrar_gunler", "medya_gunluk_bas_saat", "medya_gunluk_bit_saat",
        "medya_kalicilik", "medya_klasore_topla", "gunde_bir_kez_ac",
        "medya_acilis_saati", "medya_tekrar_dk"
    )
    for kural in kurallar:
        if not isinstance(kural, dict):
            continue
        hedefler = kural.get("hedef", [])
        if isinstance(hedefler, str):
            hedefler = [hedefler]
        hedef_normlar = [sinif_adi_normalize(h) for h in hedefler if isinstance(h, str)]
        if sinif_norm in hedef_normlar or "*" in hedef_normlar:
            for alan in izinli_alanlar:
                if alan in kural:
                    sonuc[alan] = kural[alan]
    return sonuc
def _form_durum_yolu() -> str:
    if os.name == "nt":
        return r"C:\ProgramData\AkilliTahtaKilidi\form_gonderildi.json"
    return "/var/tmp/akilli_tahta_form_gonderildi.json"
def _yerel_ip_bul() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(1.5)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "bilinmiyor"
def _google_form_urls_coz(raw_url: str) -> tuple[str, str, str]:
    """viewform ve formResponse URL'lerini ve form anahtarını döndürür."""
    u = (raw_url or "").strip()
    if not u:
        return "", "", ""
    parca = urllib.parse.urlsplit(u)
    yol = parca.path
    if yol.endswith("/formResponse"):
        view_yol = yol[:-len("/formResponse")] + "/viewform"
        resp_yol = yol
    elif yol.endswith("/viewform"):
        view_yol = yol
        resp_yol = yol[:-len("/viewform")] + "/formResponse"
    else:
        view_yol = yol.rstrip("/") + "/viewform"
        resp_yol = yol.rstrip("/") + "/formResponse"
    view_url = urllib.parse.urlunsplit((parca.scheme or "https", parca.netloc, view_yol, "", ""))
    resp_url = urllib.parse.urlunsplit((parca.scheme or "https", parca.netloc, resp_yol, "", ""))
    form_id = hashlib.sha256(resp_url.encode("utf-8")).hexdigest()[:16]
    return view_url, resp_url, form_id
def _google_form_alanlari_ayikla(html_icerik: str) -> list:
    """
    Google Form HTML sayfasındaki FB_PUBLIC_LOAD_DATA_ içinden
    (entry_id, soru_basligi, secenekler_listesi) kayıtlarını ayıklar.
    """
    sonuc = []
    m = re.search(r"FB_PUBLIC_LOAD_DATA_\s*=\s*(\[.*?\]);\s*</script>", html_icerik, re.DOTALL)
    if m:
        try:
            veri = json.loads(m.group(1))
            sorular = veri[1][1]
            if isinstance(sorular, list):
                for s in sorular:
                    if not (isinstance(s, list) and len(s) >= 5 and isinstance(s[4], list) and s[4]):
                        continue
                    baslik = str(s[1] or "").strip()
                    ilk_girdi = s[4][0]
                    if isinstance(ilk_girdi, list) and ilk_girdi and isinstance(ilk_girdi[0], int):
                        entry_id = str(ilk_girdi[0])
                        secenekler = []
                        if len(ilk_girdi) >= 2 and isinstance(ilk_girdi[1], list):
                            for opt in ilk_girdi[1]:
                                if isinstance(opt, list) and opt and isinstance(opt[0], str) and opt[0]:
                                    secenekler.append(opt[0])
                        sonuc.append((entry_id, baslik, secenekler))
        except Exception:
            sonuc = []
    if not sonuc:
        for eid in dict.fromkeys(re.findall(r'name="entry\.(\d+)"', html_icerik)):
            sonuc.append((eid, "", []))
    return sonuc
def google_form_sinif_gonder(form_url: str, sinif_adi: str, zorla: bool = False) -> tuple[bool, str]:
    """Tahtanın sınıf adını Google Form'a bir kez otomatik olarak gönderir."""
    temiz_sinif = (sinif_adi or "").strip()
    if not temiz_sinif:
        return False, "Sınıf adı boş olduğu için gönderilmedi."
    view_url, resp_url, form_id = _google_form_urls_coz(form_url)
    if not resp_url.startswith("http"):
        return False, "Geçerli bir Google Form adresi tanımlı değil."
    durum_yol = _form_durum_yolu()
    kayitlar = {}
    if os.path.exists(durum_yol):
        try:
            kayitlar = json.load(open(durum_yol, "r", encoding="utf-8"))
            if not isinstance(kayitlar, dict):
                kayitlar = {}
        except Exception:
            kayitlar = {}
    kayit_anahtari = f"{form_id}:{temiz_sinif}"
    if not zorla and kayit_anahtari in kayitlar:
        return True, "Bu sınıf adı daha önce forma gönderilmiş."
    try:
        ctx = _meb_ssl_context(True)
        req_get = urllib.request.Request(
            view_url,
            headers={"User-Agent": f"AyseEgeTahtaForm/{SURUM}"},
        )
        with _meb_urlopen(req_get, timeout=8) as resp:
            html_metin = resp.read().decode("utf-8", errors="replace")
        alanlar = _google_form_alanlari_ayikla(html_metin)
        if not alanlar:
            return False, "Form soru alanları okunamadı (form herkese açık mı?)."
        ip_str = _yerel_ip_bul()
        host_str = socket.gethostname()
        zaman_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        post_veri = {}
        for idx, (eid, baslik, secenekler) in enumerate(alanlar):
            b_low = baslik.lower()
            if "ip" in b_low:
                deger = ip_str
            elif any(k in b_low for k in ("cihaz", "host", "bilgisayar")):
                deger = host_str
            elif any(k in b_low for k in ("sürüm", "surum", "versiyon")):
                deger = SURUM
            elif any(k in b_low for k in ("tarih", "saat", "zaman")):
                deger = zaman_str
            else:
                deger = temiz_sinif
                if secenekler:
                    norm_hedef = sinif_adi_normalize(temiz_sinif)
                    for opt in secenekler:
                        if sinif_adi_normalize(opt) == norm_hedef:
                            deger = opt
                            break
            post_veri[f"entry.{eid}"] = deger
        encoded = urllib.parse.urlencode(post_veri).encode("utf-8")
        req_post = urllib.request.Request(
            resp_url,
            data=encoded,
            headers={
                "User-Agent": f"AyseEgeTahtaForm/{SURUM}",
                "Content-Type": "application/x-www-form-urlencoded; charset=utf-8",
                "Referer": view_url,
            },
        )
        with _meb_urlopen(req_post, timeout=8) as resp_p:
            durum_kodu = getattr(resp_p, "status", 200)
            if durum_kodu not in (200, 302):
                return False, f"Form sunucusu hata döndürdü: HTTP {durum_kodu}"
        kayitlar[kayit_anahtari] = {
            "sinif_adi": temiz_sinif,
            "ip": ip_str,
            "tarih": zaman_str,
        }
        try:
            os.makedirs(os.path.dirname(durum_yol), exist_ok=True)
            with open(durum_yol, "w", encoding="utf-8") as f:
                json.dump(kayitlar, f, ensure_ascii=False, indent=2)
            if os.name != "nt":
                try:
                    os.chmod(durum_yol, 0o644)
                except OSError:
                    pass
        except OSError:
            pass
        return True, f"'{temiz_sinif}' sınıf adı Google Form'a gönderildi."
    except Exception as exc:
        return False, f"Form gönderim hatası: {exc}"
def mevcut_kullanici_adi() -> str:
    try:
        return getpass.getuser().strip().lower()
    except Exception:
        return os.environ.get("USER", os.environ.get("USERNAME", "")).strip().lower()
def parse_saat(saat_str: str) -> time:
    saat, dakika = map(int, saat_str.strip().split(":"))
    if not (0 <= saat <= 23 and 0 <= dakika <= 59):
        raise ValueError("Geçersiz saat")
    return time(hour=saat, minute=dakika)
def _tarih_saat_coz(metin: str, bitis_mi: bool = False):
    s = (metin or "").strip()
    if not s:
        return None
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%d.%m.%Y %H:%M", "%Y-%m-%d", "%d.%m.%Y"):
        try:
            dt = datetime.strptime(s, fmt)
            if fmt in ("%Y-%m-%d", "%d.%m.%Y") and bitis_mi:
                dt = dt.replace(hour=23, minute=59, second=59)
            return dt
        except ValueError:
            continue
    return None
def aktif_duyuru_getir(ayar: dict, simdi_dt: datetime = None) -> str:
    """
    Süreli veya süresiz duyuruyu çözer.
    Hem ayrı duyuru_baslangic / duyuru_bitis alanlarını hem de
    OTA uyumlu '[2026-12-04 14:25] Metin' veya '[2026-12-04 08:25 | 2026-12-04 14:25] Metin'
    biçimini destekler. Süresi dolmuşsa boş string döndürür.
    """
    ham = (ayar.get("duyuru") or "").strip()
    if not ham:
        return ""
    simdi = simdi_dt or datetime.now()
    bas_str = (ayar.get("duyuru_baslangic") or "").strip()
    bit_str = (ayar.get("duyuru_bitis") or "").strip()
    metin = ham
    # Başta [bitiş] veya [başlangıç | bitiş] etiketi varsa ayıkla
    if ham.startswith("[") and "]" in ham:
        etiket, _, kalan = ham[1:].partition("]")
        kalan = kalan.strip()
        if "|" in etiket:
            p1, _, p2 = etiket.partition("|")
            if _tarih_saat_coz(p1) is not None or _tarih_saat_coz(p2, True) is not None:
                bas_str = p1.strip() or bas_str
                bit_str = p2.strip() or bit_str
                metin = kalan
        else:
            if _tarih_saat_coz(etiket, True) is not None:
                bit_str = etiket.strip()
                metin = kalan
    if not metin:
        return ""
    bas_dt = _tarih_saat_coz(bas_str, bitis_mi=False)
    bit_dt = _tarih_saat_coz(bit_str, bitis_mi=True)
    if bas_dt is not None and simdi < bas_dt:
        return ""
    if bit_dt is not None and simdi >= bit_dt:
        return ""
    return metin
def _kayan_yazi_sure_coz(ham: str):
    """
    '[5dk] Mesaj', '[30sn] Mesaj' veya '[1sa] Mesaj' biçimini çözer.
    Dönüş: (sure_saniye_veya_None, temiz_metin)
    """
    m = re.match(r"^\[\s*(\d+)\s*(dk|dakika|sn|saniye|sa|saat)\s*\]\s*(.+)$", ham, re.IGNORECASE)
    if not m:
        return None, ham
    miktar = int(m.group(1))
    birim = m.group(2).lower()
    metin = m.group(3).strip()
    if birim.startswith("sn") or birim.startswith("saniye"):
        return max(10, miktar), metin
    if birim.startswith("sa"):
        return max(60, miktar * 3600), metin
    return max(10, miktar * 60), metin
def aktif_kayan_yazi_coz(ayar: dict, simdi_dt: datetime = None):
    """
    Kayan yazı metnini ve varsa 'göründüğü andan itibaren' süresini (sn) döndürür.
    Dönüş: (anahtar_str, temiz_metin, sure_sn_veya_None)
    """
    ham = (ayar.get("kayan_yazi") or "").strip()
    if not ham:
        return "", "", None
    sure_sn, temiz = _kayan_yazi_sure_coz(ham)
    if sure_sn is not None:
        if not temiz:
            return "", "", None
        anahtar = hashlib.sha256(ham.encode("utf-8")).hexdigest()[:16]
        return anahtar, temiz, sure_sn
    gecici = {"duyuru": ham, "duyuru_baslangic": "", "duyuru_bitis": ""}
    metin = aktif_duyuru_getir(gecici, simdi_dt)
    if not metin:
        return "", "", None
    anahtar = hashlib.sha256(ham.encode("utf-8")).hexdigest()[:16]
    return anahtar, metin, None
def ortama_ve_zamana_uygun_mu(
    simdi_dt: datetime,
    ayar: dict,
    ortam_modu: str,
    bas_str: str,
    bit_str: str,
    bitis_modu: str = "tarih_saat",
    tekrar_tipi: str = "tek_sefer",
    tekrar_gunler: list = None,
    gunluk_bas_saat: str = "",
    gunluk_bit_saat: str = "",
) -> tuple[bool, bool]:
    """
    Dönüş: (su_an_gosterilsin_mi, arka_planda_bekletilsin_mi)
    - 'derste': Yalnızca ders saatindeyken gösterir; teneffüse girince sonlanmaz, arka planda beklemeye alır.
    - 'teneffuste': Yalnızca teneffüsteyken gösterir; derse girince sonlanmaz, arka planda beklemeye alır.
    - bitis_modu == 'ders_sonu': aktif ders bitince süre dolmuş sayılır.
    - bitis_modu == 'teneffus_sonu': aktif teneffüs bitince süre dolmuş sayılır.
    - bitis_dt varsa ve simdi_dt >= bitis_dt ise kalıcı olarak sonlanır.
    """
    bas_dt = _tarih_saat_coz(bas_str, bitis_mi=False)
    bit_dt = _tarih_saat_coz(bit_str, bitis_mi=False)
    if bas_dt is not None and simdi_dt < bas_dt:
        return (False, True)
    if bit_dt is not None and simdi_dt >= bit_dt:
        return (False, False)

    t_tip = (tekrar_tipi or "tek_sefer").strip().lower()
    if t_tip == "secili_gunler" and isinstance(tekrar_gunler, list) and tekrar_gunler:
        gun_adlari = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")
        bugun_ad = gun_adlari[simdi_dt.weekday()] if 0 <= simdi_dt.weekday() < 7 else ""
        if bugun_ad not in tekrar_gunler:
            return (False, True)

    if t_tip in ("her_gun", "secili_gunler") or (gunluk_bas_saat and gunluk_bit_saat):
        gb = (gunluk_bas_saat or "").strip()
        gt = (gunluk_bit_saat or "").strip()
        if gb and gt:
            try:
                t_bas = parse_saat(gb)
                t_bit = parse_saat(gt)
                if not (t_bas <= simdi_dt.time() < t_bit):
                    return (False, True)
            except ValueError:
                pass

    derste_mi = aktif_ders_bul(simdi_dt, ayar) is not None
    teneffuste_mi = (not derste_mi) and egitim_gunu_ve_saati_icinde_mi(simdi_dt, ayar)

    b_mod = (bitis_modu or "tarih_saat").strip().lower()
    if b_mod == "ders_sonu" and not derste_mi:
        return (False, False)
    if b_mod == "teneffus_sonu" and not teneffuste_mi:
        return (False, False)

    o_mod = (ortam_modu or "her_zaman").strip().lower()
    if o_mod == "derste":
        if derste_mi:
            return (True, False)
        return (False, True)
    if o_mod == "teneffuste":
        if not derste_mi:
            return (True, False)
        return (False, True)
    return (True, False)

def aktif_kayan_yazi_getir(ayar: dict, simdi_dt: datetime = None) -> str:
    _, metin, _ = aktif_kayan_yazi_coz(ayar, simdi_dt)
    return metin
def kullanici_listesi_temizle(deger) -> list:
    if isinstance(deger, str):
        parcalar = [p.strip().lower() for p in deger.split(",") if p.strip()]
        return parcalar or ["*"]
    if isinstance(deger, list):
        return [str(p).strip().lower() for p in deger if str(p).strip()]
    return []
def ayarlari_yukle() -> dict:
    ayar = {
        "yonetici_sifre_hash": VARSAYILAN_AYARLAR["yonetici_sifre_hash"],
        "etap_yetkili_sifre_hash": VARSAYILAN_AYARLAR["etap_yetkili_sifre_hash"],
        "mesai_disi_sure_sn": VARSAYILAN_AYARLAR["mesai_disi_sure_sn"],
        "mesai_disi_max_hak": VARSAYILAN_AYARLAR["mesai_disi_max_hak"],
        "sabah_acilis_izni": VARSAYILAN_AYARLAR["sabah_acilis_izni"],
        "otomatik_acilis_aktif": VARSAYILAN_AYARLAR["otomatik_acilis_aktif"],
        "otomatik_acilis_saati": VARSAYILAN_AYARLAR["otomatik_acilis_saati"],
        "cikis_kapatma_saati": VARSAYILAN_AYARLAR["cikis_kapatma_saati"],
        "uyari_saniye": VARSAYILAN_AYARLAR["uyari_saniye"],
        "hafta_sonu_kilitli": VARSAYILAN_AYARLAR["hafta_sonu_kilitli"],
        "yetkili_kullanicilar": list(VARSAYILAN_AYARLAR["yetkili_kullanicilar"]),
        "egitim_kullanicilari": list(VARSAYILAN_AYARLAR["egitim_kullanicilari"]),
        "tema": VARSAYILAN_AYARLAR["tema"],
        "sinif_adi": VARSAYILAN_AYARLAR["sinif_adi"],
        "duyuru": VARSAYILAN_AYARLAR["duyuru"],
        "kayan_yazi": VARSAYILAN_AYARLAR["kayan_yazi"],
        "kayan_yazi_konum": VARSAYILAN_AYARLAR["kayan_yazi_konum"],
        "kayan_yazi_ofset_px": 0,
        "yayin_ortami": "derste",
        "yayin_baslangic": "",
        "yayin_bitis": "",
        "yayin_bitis_modu": "tarih_saat",
        "medya_url": VARSAYILAN_AYARLAR["medya_url"],
        "medya_tipi": VARSAYILAN_AYARLAR["medya_tipi"],
        "medya_adi": "",
        "medya_aksiyon": "ac",
        "medya_modu": "her_zaman",
        "medya_baslangic": "",
        "medya_bitis": "",
        "medya_bitis_modu": "tarih_saat",
    "link_url": "",
    "youtube_url": "",
    "link_aciklama": "",
        "gunluk_ders_programlari": {},
        "sifre_ayni_mi": True,
        "ozel_bilmeceler": [],
        "ozel_sozler": [],
        "ozel_gunler": {},
        "duyuru_baslangic": VARSAYILAN_AYARLAR["duyuru_baslangic"],
        "duyuru_bitis": VARSAYILAN_AYARLAR["duyuru_bitis"],
        "guncelleme_url": VARSAYILAN_AYARLAR["guncelleme_url"],
        "telemetri_url": "",
        "form_url": VARSAYILAN_AYARLAR["form_url"],
        "ders_araliklari": [list(d) for d in VARSAYILAN_DERSLER],
    }
    yol = ayar_dosya_yolu()
    if os.path.exists(yol):
        try:
            with open(yol, "r", encoding="utf-8") as f:
                veri = json.load(f)
            if isinstance(veri, dict):
                if isinstance(veri.get("yonetici_sifre_hash"), str) and len(veri["yonetici_sifre_hash"]) == 64:
                    ayar["yonetici_sifre_hash"] = veri["yonetici_sifre_hash"]
                if isinstance(veri.get("etap_yetkili_sifre_hash"), str) and len(veri["etap_yetkili_sifre_hash"]) == 64:
                    ayar["etap_yetkili_sifre_hash"] = veri["etap_yetkili_sifre_hash"]
                if isinstance(veri.get("mesai_disi_sure_sn"), int) and 15 <= veri["mesai_disi_sure_sn"] <= 300:
                    ayar["mesai_disi_sure_sn"] = veri["mesai_disi_sure_sn"]
                for saat_alan in ("sabah_acilis_izni", "otomatik_acilis_saati", "cikis_kapatma_saati"):
                    if isinstance(veri.get(saat_alan), str):
                        val = veri[saat_alan].strip()
                        if val == "":
                            ayar[saat_alan] = ""
                        else:
                            parse_saat(val)
                            ayar[saat_alan] = val
                if isinstance(veri.get("otomatik_acilis_aktif"), bool):
                    ayar["otomatik_acilis_aktif"] = veri["otomatik_acilis_aktif"]
                if isinstance(veri.get("uyari_saniye"), int) and 5 <= veri["uyari_saniye"] <= 120:
                    ayar["uyari_saniye"] = veri["uyari_saniye"]
                if isinstance(veri.get("hafta_sonu_kilitli"), bool):
                    ayar["hafta_sonu_kilitli"] = veri["hafta_sonu_kilitli"]
                if "yetkili_kullanicilar" in veri:
                    ayar["yetkili_kullanicilar"] = kullanici_listesi_temizle(veri["yetkili_kullanicilar"])
                if "egitim_kullanicilari" in veri:
                    ayar["egitim_kullanicilari"] = kullanici_listesi_temizle(veri["egitim_kullanicilari"]) or ["*"]
                if veri.get("tema") in TEMALAR:
                    ayar["tema"] = veri["tema"]
                if isinstance(veri.get("sinif_adi"), str):
                    ayar["sinif_adi"] = veri["sinif_adi"].strip()
                if isinstance(veri.get("duyuru"), str):
                    ayar["duyuru"] = veri["duyuru"].strip()
                if isinstance(veri.get("duyuru_baslangic"), str):
                    ayar["duyuru_baslangic"] = veri["duyuru_baslangic"].strip()
                if isinstance(veri.get("duyuru_bitis"), str):
                    ayar["duyuru_bitis"] = veri["duyuru_bitis"].strip()
                if isinstance(veri.get("guncelleme_url"), str):
                    ayar["guncelleme_url"] = veri["guncelleme_url"].strip().rstrip("/")
                if isinstance(veri.get("form_url"), str):
                    ayar["form_url"] = veri["form_url"].strip()
                if isinstance(veri.get("ders_araliklari"), list) and len(veri["ders_araliklari"]) > 0:
                    gecerli = []
                    for satir in veri["ders_araliklari"]:
                        if len(satir) >= 2:
                            b1, b2 = parse_saat(satir[0]), parse_saat(satir[1])
                            if b1 < b2:
                                ad = str(satir[2]).strip() if len(satir) >= 3 and str(satir[2]).strip() else f"{len(gecerli)+1}. Ders"
                                gecerli.append([satir[0].strip(), satir[1].strip(), ad])
                    if gecerli:
                        gecerli.sort(key=lambda x: parse_saat(x[0]))
                        ayar["ders_araliklari"] = gecerli
        except Exception:
            pass
    if not ayar.get("sinif_adi"):
        ayar["sinif_adi"] = yerel_sinif_adi_oku()
    return ayar
def ayarlari_kaydet(ayar: dict, dogrulanan_sifre: str = "") -> tuple[bool, str]:
    yol = ayar_dosya_yolu()
    # 1) Dosya doğrudan yazılabilirse (Windows veya koruma servisi olmayan Pardus kurulumu) hemen kaydet
    try:
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f:
            json.dump(ayar, f, ensure_ascii=False, indent=2)
        return True, "Kayıt başarılı! Ayarlar kaydedildi ve anında uygulandı."
    except PermissionError:
        pass
    except OSError as exc_direct:
        if os.name == "nt" or not os.path.isdir("/var/lib/akilli-tahta-kilidi"):
            return False, f"Dosya yazma hatası ({yol}): {exc_direct}"

    # 2) Pardus/Linux sistemde ayarlar.json root:root + chattr +i ile kilitliyse koruma servisi üzerinden kaydet
    if os.name != "nt" and os.path.isdir("/var/lib/akilli-tahta-kilidi"):
        istek_yol = "/tmp/akilli_tahta_ayar_istek.json"
        sonuc_yol = "/tmp/akilli_tahta_ayar_sonuc.txt"
        try:
            if os.path.exists(sonuc_yol):
                try:
                    os.remove(sonuc_yol)
                except OSError:
                    pass
            with open(istek_yol, "w", encoding="utf-8") as f:
                json.dump({"sifre": dogrulanan_sifre, "ayarlar": ayar}, f, ensure_ascii=False)
            os.chmod(istek_yol, 0o600)
            for _ in range(25):
                if os.path.exists(sonuc_yol):
                    with open(sonuc_yol, "r", encoding="utf-8") as f:
                        satir = f.read().strip()
                    try:
                        os.remove(sonuc_yol)
                    except OSError:
                        pass
                    durum, _, mesaj = satir.partition("|")
                    return (durum == "OK"), (mesaj or "Kayıt başarılı! Ayarlar güvenli biçimde kaydedildi.")
                _time.sleep(0.2)
            return False, "Ayar dosyası (ayarlar.json) yazma korumalı ve akilli-tahta-koruma servisi yanıt vermedi. Çözüm: Güncel v19.38 paketiyle 'sudo bash kur.sh' çalıştırın."
        except Exception as exc:
            return False, f"Güvenli kayıt hatası: {exc}"
    return False, f"Ayarlar dosyasına ({yol}) yazma izni yok."
def sifre_ozetle(sifre: str) -> str:
    return hashlib.sha256((SIFRE_TUZ + sifre.strip()).encode("utf-8")).hexdigest()
def yonetici_sifresi_dogru_mu(girilen: str, ayar: dict = None) -> bool:
    hedef_hash = (ayar or ayarlari_yukle())["yonetici_sifre_hash"]
    return sifre_ozetle(girilen) == hedef_hash
def etap_yetkili_sifresi_dogru_mu(girilen: str, ayar: dict = None) -> bool:
    hedef_hash = (ayar or ayarlari_yukle()).get("etap_yetkili_sifre_hash", VARSAYILAN_ETAP_YETKILI_HASH)
    return sifre_ozetle(girilen) == hedef_hash
def yetkili_oturum_mu(kullanici: str, ayar: dict) -> bool:
    """Etap Yetkili (etapadmin) vb. bakım yetkisine sahip kullanıcı mı?"""
    k = kullanici.strip().lower()
    yetkililer = [u.strip().lower() for u in ayar.get("yetkili_kullanicilar", [])]
    return k in yetkililer
def egitim_oturumu_izinli_mi(kullanici: str, ayar: dict) -> bool:
    """Ders saatlerinde bu kullanıcının tahtayı açmasına izin var mı?"""
    k = kullanici.strip().lower()
    if yetkili_oturum_mu(k, ayar):
        return True
    izinliler = [u.strip().lower() for u in ayar.get("egitim_kullanicilari", ["*"])]
    return ("*" in izinliler) or (k in izinliler)
def hafta_sonu_serbest_mi(simdi_dt: datetime, ayar: dict) -> bool:
    """Hafta sonu (Cumartesi/Pazar) ve hafta sonu kilidi kapalıysa kilit tamamen devre dışıdır."""
    return simdi_dt.weekday() >= 5 and not ayar.get("hafta_sonu_kilitli", False)
def egitim_gunu_ve_saati_icinde_mi(simdi_dt: datetime, ayar: dict) -> bool:
    """Sabah açılış izni (08:25) ile kapanma saati (15:55) arası eğitim zaman dilimi mi?"""
    if simdi_dt.weekday() >= 5:
        return not ayar.get("hafta_sonu_kilitli", False)
    simdi_t = simdi_dt.time()
    sabah_str = ayar.get("sabah_acilis_izni", "08:25") or "08:25"
    kap_str = ayar.get("cikis_kapatma_saati", "17:30") or "15:55"
    try:
        return parse_saat(sabah_str) <= simdi_t < parse_saat(kap_str)
    except ValueError:
        return True
def teneffusleri_hesapla(dersler: list) -> list:
    sirali = sorted(dersler, key=lambda d: parse_saat(d[0]))
    teneffusler = []
    for i in range(len(sirali) - 1):
        bit1 = sirali[i][1]
        bas2 = sirali[i + 1][0]
        if parse_saat(bit1) < parse_saat(bas2):
            fark_dk = (parse_saat(bas2).hour * 60 + parse_saat(bas2).minute) - (
                parse_saat(bit1).hour * 60 + parse_saat(bit1).minute
            )
            ad = "Öğle Teneffüsü" if fark_dk >= 25 else f"{i + 1}. Teneffüs"
            teneffusler.append((bit1, bas2, ad))
    return teneffusler
def gunluk_ders_listesi_getir(simdi_dt: datetime, ayar: dict) -> list:
    """Bugünün hafta içi adına göre özel ders programı varsa onu, yoksa genel ders_araliklari listesini döner."""
    gun_adlari = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")
    bugun_adi = gun_adlari[simdi_dt.weekday()] if 0 <= simdi_dt.weekday() < 7 else ""
    ozel_gun_prog = ayar.get("gunluk_ders_programlari") or {}
    if isinstance(ozel_gun_prog, dict) and bugun_adi in ozel_gun_prog:
        lst = ozel_gun_prog[bugun_adi]
        if isinstance(lst, list) and len(lst) > 0:
            return lst
    return ayar.get("ders_araliklari") or VARSAYILAN_DERSLER

def aktif_ders_bul(simdi_dt: datetime, ayar: dict):
    if ayar.get("hafta_sonu_kilitli", False) and simdi_dt.weekday() >= 5:
        return None
    simdi_t = simdi_dt.time()
    dersler = gunluk_ders_listesi_getir(simdi_dt, ayar)
    sabah_str = ayar.get("sabah_acilis_izni", "08:25")
    if sabah_str and dersler:
        try:
            sabah_t = parse_saat(sabah_str)
            ilk_ders_t = parse_saat(dersler[0][0])
            if sabah_t <= simdi_t < ilk_ders_t:
                return (-1, sabah_str, dersler[0][0], "Sabah Hazırlık")
        except ValueError:
            pass
    for idx, (bas_str, bit_str, ad) in enumerate(dersler):
        if parse_saat(bas_str) <= simdi_t < parse_saat(bit_str):
            return (idx, bas_str, bit_str, ad)
    return None
def kilit_donemi_bilgisi(simdi_dt: datetime, ayar: dict):
    bugun = simdi_dt.date()
    simdi_t = simdi_dt.time()
    dersler = sorted(gunluk_ders_listesi_getir(simdi_dt, ayar), key=lambda d: parse_saat(d[0]))
    if ayar.get("hafta_sonu_kilitli", False) and simdi_dt.weekday() >= 5:
        return (f"haftasonu_{bugun}", "Hafta Sonu — Yalnızca Etap Yetkili", None, 0)
    teneffusler = teneffusleri_hesapla(dersler)
    for idx, (bas_str, bit_str, ad) in enumerate(teneffusler):
        if parse_saat(bas_str) <= simdi_t < parse_saat(bit_str):
            bit_dt = datetime.combine(bugun, parse_saat(bit_str))
            return (f"teneffus_{bas_str}_{bit_str}", ad, bit_dt, idx)
    sabah_str = ayar.get("sabah_acilis_izni", "08:25") or (dersler[0][0] if dersler else "08:25")
    sabah_t = parse_saat(sabah_str)
    if simdi_t < sabah_t:
        return (f"ders_oncesi_{bugun}", "Eğitim Saati Dışı (Sabah)", datetime.combine(bugun, sabah_t), 8)
    return (f"ders_sonrasi_{bugun}", "Eğitim Saati Dışı — Yalnızca Etap Yetkili", None, 9)
def kapanma_penceresinde_mi(simdi_dt: datetime, ayar: dict) -> bool:
    """
    Otomatik kapanma YALNIZCA okul günlerinde ve kapanma saatinden sonraki
    2 dakikalık pencerede (örn. 15:55:00 - 15:56:59) tetiklenir.
    Böylece akşam 16:05'te veya hafta sonu bakım için tahta açıldığında ASLA kapanmaz!
    """
    if simdi_dt.weekday() >= 5:
        return False
    kap_str = ayar.get("cikis_kapatma_saati", "17:30")
    if not kap_str:
        return False
    try:
        kap_dt = datetime.combine(simdi_dt.date(), parse_saat(kap_str))
        return kap_dt <= simdi_dt < (kap_dt + timedelta(minutes=2))
    except ValueError:
        return False
def teneffus_bilmecesi_getir(tarih, slot_indeksi: int) -> tuple[str, str]:
    indeks = (tarih.toordinal() * 11 + slot_indeksi * 3) % len(ZEKA_BILMECELERI)
    return ZEKA_BILMECELERI[indeks]
def gunun_mesajini_getir(tarih, slot_indeksi: int = 0) -> tuple[str, str, bool]:
    anahtar = (tarih.month, tarih.day)
    if anahtar in MEB_OZEL_GUNLER:
        baslik, mesaj = MEB_OZEL_GUNLER[anahtar]
        return baslik, mesaj, True
    for ay, bas_g, bit_g, baslik, mesaj in MEB_OZEL_HAFTALAR:
        if tarih.month == ay and bas_g <= tarih.day <= bit_g:
            return baslik, mesaj, True
    indeks = (tarih.toordinal() * 13 + slot_indeksi * 5) % len(EGITIM_SOZLERI)
    soz, yazar = EGITIM_SOZLERI[indeks]
    return "", f"“{soz}”  — {yazar}", False
def manuel_kilit_tetik_yolu() -> str:
    if os.name == "nt":
        ortak = r"C:\ProgramData\AkilliTahtaKilidi"
        if os.path.isdir(ortak):
            return os.path.join(ortak, "manuel_kilit.flag")
        return os.path.join(tempfile.gettempdir(), "akilli_tahta_manuel_kilit.flag")
    uid = os.getuid() if hasattr(os, "getuid") else 0
    return os.path.join(tempfile.gettempdir(), f"akilli_tahta_manuel_kilit_{uid}.flag")
def manuel_kilit_tetikle():
    yol = manuel_kilit_tetik_yolu()
    try:
        with open(yol, "w", encoding="utf-8") as f:
            f.write("KILITLE")
        if os.name != "nt":
            try:
                os.chmod(yol, 0o666)
            except OSError:
                pass
    except OSError:
        pass
def tek_ornek_kilidi_al():
    if os.name == "nt":
        try:
            import ctypes
            mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "Global\\AyseEgeAkilliTahtaKilidiMutex")
            if ctypes.windll.kernel32.GetLastError() == 183:
                sys.exit(0)
            return mutex
        except Exception:
            return None
    if fcntl is None:
        return None
    uid = os.getuid() if hasattr(os, "getuid") else 0
    kilit_yolu = os.path.join(tempfile.gettempdir(), f"akilli_tahta_kilidi_{uid}.lock")
    try:
        dosya = open(kilit_yolu, "w")
        fcntl.flock(dosya.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        dosya.write(str(os.getpid()))
        dosya.flush()
        return dosya
    except OSError:
        sys.exit(0)
# ==============================================================================
# ANA KİLİT UYGULAMASI + KAPSAMLI YÖNETİCİ AYAR PANELİ
# ==============================================================================
def _masaustu_ikonu_dogrula():
    """Pardus/Linux oturumunda masaustu 'Tahtayi Kilitle' simgesini ve otomatik baslatmayi otomatik olusturur."""
    if os.name == "nt":
        return
    try:
        ev = os.path.expanduser("~")
        if not ev or ev == "/root":
            return
        betik_yol = "/opt/akilli-tahta-kilidi/akilli_tahta_kilidi.py"
        if not os.path.exists(betik_yol):
            betik_yol = os.path.abspath(__file__)
        ikon = "/opt/akilli-tahta-kilidi/okul_logo.png"
        if not os.path.exists(ikon):
            ikon = "system-lock-screen"

        masa_dizinleri = []
        try:
            out = subprocess.check_output(["xdg-user-dir", "DESKTOP"], stderr=subprocess.DEVNULL, timeout=2)
            xdg_d = out.decode("utf-8", errors="ignore").strip()
            if xdg_d and os.path.isdir(xdg_d) and xdg_d != ev:
                masa_dizinleri.append(xdg_d)
        except Exception:
            pass
        for alt in ("Masaüstü", "Desktop"):
            p = os.path.join(ev, alt)
            if os.path.isdir(p) and p not in masa_dizinleri:
                masa_dizinleri.append(p)

        desktop_icerik = (
            "[Desktop Entry]\n"
            "Version=1.0\n"
            "Type=Application\n"
            "Name=Tahtayı Kilitle\n"
            "Comment=Akıllı Tahtayı Yönetici Şifresiyle Kilitle\n"
            f"Exec=python3 {betik_yol} --kilitle\n"
            f"Icon={ikon}\n"
            "Terminal=false\n"
            "Categories=System;\n"
        )
        for d in masa_dizinleri:
            hedef_f = os.path.join(d, "Tahtayi_Kilitle.desktop")
            yaz_gerekli = True
            if os.path.exists(hedef_f):
                try:
                    mevcut = open(hedef_f, "r", encoding="utf-8", errors="ignore").read()
                    if f"Exec=python3 {betik_yol} --kilitle" in mevcut:
                        yaz_gerekli = False
                except OSError:
                    pass
            if yaz_gerekli:
                try:
                    with open(hedef_f, "w", encoding="utf-8") as f:
                        f.write(desktop_icerik)
                    os.chmod(hedef_f, 0o755)
                except OSError:
                    continue
            if shutil.which("gio"):
                try:
                    subprocess.run(
                        ["gio", "set", hedef_f, "metadata::trusted", "true"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=3,
                    )
                except Exception:
                    pass

        # Sistem genelinde autostart yoksa kullanici autostart dizinine ekle
        if not os.path.exists("/etc/xdg/autostart/akilli-tahta-kilidi.desktop"):
            oto_dir = os.path.join(ev, ".config", "autostart")
            oto_f = os.path.join(oto_dir, "akilli-tahta-kilidi.desktop")
            if not os.path.exists(oto_f):
                try:
                    os.makedirs(oto_dir, exist_ok=True)
                    with open(oto_f, "w", encoding="utf-8") as f:
                        f.write(
                            "[Desktop Entry]\n"
                            "Type=Application\n"
                            "Name=Akıllı Tahta Kilidi\n"
                            f"Exec=python3 {betik_yol}\n"
                            f"Icon={ikon}\n"
                            "Terminal=false\n"
                            "X-GNOME-Autostart-enabled=true\n"
                        )
                    os.chmod(oto_f, 0o644)
                except OSError:
                    pass
    except Exception:
        pass

class AkilliTahtaKilidi:
    def __init__(self, root: "tk.Tk", test_kilit: bool = False):
        self.root = root
        self.ayarlar = ayarlari_yukle()
        self.tema = TEMALAR[self.ayarlar["tema"]]
        self.aktif_kullanici = mevcut_kullanici_adi()
        self.root.title("Akıllı Tahta Teneffüs Kilidi")
        self.root.configure(bg=self.tema["BG_ANA"])
        self.kilitli = False
        self.manuel_kilit_aktif = test_kilit
        self.manuel_acilan_donem = None
        self.kapatma_tetiklendi_bugun = False
        self._saat_referans_ts = _time.time()
        self._saat_referans_mono = _time.monotonic()
        self._ag_saati_alindi = False
        self._son_ag_saati_ts = 0.0
        self._ag_saati_calisiyor = False
        self.son_tarih = self._gercek_simdi().date()
        self._son_ayar_mtime = self._ayar_mtime_al()
        self._son_ayar_kontrol_ts = 0.0
        self._temel_ayarlar = dict(self.ayarlar)
        self._merkez_uzak_veri = {}
        self._sinif_uzak_veri = {}
        self._son_sinif_ota_ts = 0.0
        self._sinif_ota_calisiyor = False
        self._son_form_kontrol_ts = 0.0
        self._form_gonderim_calisiyor = False
        self.sinif_giris_pencere = None
        self.ilk_kurulum_pencere = None
        self.klavye_acik = False
        self.yonetici_pencere = None
        self.mesai_disi_dogrulama_aktif = False
        self.mesai_disi_kalan_hak = self.ayarlar.get("mesai_disi_max_hak", 3)
        self.mesai_disi_kalan_sn = self.ayarlar.get("mesai_disi_sure_sn", 60)
        self._okul_logo_img = None
        self._bolum_logo_img = None
        self._bayrak_kareleri = []
        self._bayrak_indeks = 0
        self._son_bilmece_anahtar = None
        self._aktif_soru = ""
        self._aktif_cevap = ""
        self.uyari_pencere = None
        self.uyari_cerceve = None
        self.uyari_baslik_lbl = None
        self.uyari_sayac_lbl = None
        self.kayan_pencere = None
        self.kayan_tuval = None
        self.kayan_golge_id = None
        self.kayan_metin_id = None
        self._aktif_kayan_metin = ""
        self._aktif_kayan_anahtar = ""
        self._kayan_ilk_gorulme = {}
        self._kayan_x = 0.0
        self.ekran_w = self.root.winfo_screenwidth()
        self.ekran_h = self.root.winfo_screenheight()
        # Vestel (1920x1080) icin olcek=1.0 (degismez), Aidata 4K (3840x2160) icin otomatik buyutme
        self._olcek = max(1.0, min(2.0, min(self.ekran_w / 1920.0, self.ekran_h / 1080.0)))
        self.hatirlatma_pencere = None
        self._hatirlatma_ders_anahtar = ""
        self._hatirlatma_180_gosterildi = False
        self._hatirlatma_ek_sn = 0
        self._hatirlatma_ek_gosterildi = False
        self.kapanma_uzatma_pencere = None
        self._kapanma_uzatma_sayac_lbl = None
        self._kapanma_hedef_dt = None
        self._uzatma_bitis_dt = None
        self._kapanma_uyari_anahtar = ""
        self.root.protocol("WM_DELETE_WINDOW", self.engelle)
        self._kisayollari_engelle()
        self.root.withdraw()
        self.baglanti_pencere = None
        self.baglanti_cerceve = None
        self.baglanti_baslik_lbl = None
        self.baglanti_aciklama_lbl = None
        self.baglanti_url_lbl = None
        self._aktif_baglanti_url = ""
        self._aktif_baglanti_anahtar = ""
        self._kapatilan_baglanti_anahtar = ""
        self._son_raporlanan_mesaj_hash = ""
        self._son_raporlanan_belge_hash = ""
        self._son_raporlanan_belge_durum = ""
        self._son_raporlanan_url_hash = ""
        self._son_heartbeat_ts = 0.0
        self._arayuzu_olustur()
        self._kilit_uyari_penceresi_olustur()
        self._kayan_yazi_penceresi_olustur()
        self._baglanti_bildirim_karti_olustur()
        threading.Thread(target=_masaustu_ikonu_dogrula, daemon=True).start()
        # Başlangıç durumu: Eğitim saati dışındaysa yetkili kullanıcı (Etap Yetkili) serbesttir, diğerleri anında kilitlenir!
        simdi = datetime.now()
        if self.manuel_kilit_aktif:
            self._bilmece_guncelle(simdi.date(), simdi.minute % 8, kalan_sn=45)
            self.kilitle(aciklama="Manuel Kilit")
        elif not hafta_sonu_serbest_mi(simdi, self.ayarlar) and not self._bakim_serbest_mi(simdi):
            if aktif_ders_bul(simdi, self.ayarlar) is None or not egitim_oturumu_izinli_mi(self.aktif_kullanici, self.ayarlar):
                _anahtar, baslik, sonraki_dt, slot_idx = kilit_donemi_bilgisi(simdi, self.ayarlar)
                kalan_sn = max(0, int((sonraki_dt - simdi).total_seconds())) if sonraki_dt else 9999
                self._bilmece_guncelle(simdi.date(), slot_idx, kalan_sn)
                self.kilitle(aciklama=baslik)
        self._ag_saati_senkronize_baslat(zorla=True)
        self.zaman_kontrol()
        self.odak_koru()
        self.bayrak_animasyon()
        self._kayan_yazi_animasyon()
        self.root.after(700, self._ilk_kurulum_tahta_adi_kontrol)
    def _bakim_serbest_mi(self, simdi_dt: datetime) -> bool:
        # Etap Yetkili dahil tüm oturumlarda program çalışır; mesai dışı açılış yalnızca 'etap+pardus!' doğrulamasıyla açılır.
        return False

    def _gercek_simdi(self) -> datetime:
        """
        Sistem saati degistirilse bile _time.monotonic() + ag saati (HTTP Date) referansiyla
        gercek zamani hesaplar. Tarih/saat hilesini ve geri alindiginda kilidin takilmasini engeller.
        """
        gecen = _time.monotonic() - self._saat_referans_mono
        return datetime.fromtimestamp(self._saat_referans_ts + gecen)

    def _ag_saati_senkronize_baslat(self, zorla: bool = False):
        """Arka planda HTTP Date basligindan gercek ag saatini alip monotonic saate sabitler."""
        if self._ag_saati_calisiyor:
            return
        mono_simdi = _time.monotonic()
        if not zorla and self._ag_saati_alindi and (mono_simdi - self._son_ag_saati_ts < 300.0):
            return
        if not zorla and not self._ag_saati_alindi and (mono_simdi - self._son_ag_saati_ts < 30.0):
            return
        self._son_ag_saati_ts = mono_simdi
        self._ag_saati_calisiyor = True

        def _cek():
            try:
                hedefler = [
                    "https://raw.githubusercontent.com",
                    "https://api.github.com",
                    "https://www.google.com/generate_204",
                ]
                for u in hedefler:
                    try:
                        req = urllib.request.Request(u, method="HEAD", headers={"User-Agent": f"AyseEgeTahtaTime/{SURUM}"})
                        with _meb_urlopen(req, timeout=5) as resp:
                            date_hdr = resp.headers.get("Date")
                            if date_hdr:
                                dt_utc = parsedate_to_datetime(date_hdr)
                                self._saat_referans_ts = dt_utc.timestamp()
                                self._saat_referans_mono = _time.monotonic()
                                self._ag_saati_alindi = True
                                return
                    except Exception:
                        continue
            finally:
                self._ag_saati_calisiyor = False

        threading.Thread(target=_cek, daemon=True).start()
    def _kisayollari_engelle(self):
        engellenecekler = [
            "<Alt-F4>", "<Alt-Tab>", "<Alt-Escape>", "<Escape>",
            "<Control-w>", "<Control-W>", "<Control-q>", "<Control-Q>",
            "<Control-c>", "<Control-C>", "<Control-Alt-Delete>",
            "<Super_L>", "<Super_R>", "<Meta_L>", "<Meta_R>",
        ]
        for f_no in range(1, 13):
            engellenecekler.append(f"<F{f_no}>")
            engellenecekler.append(f"<Alt-F{f_no}>")
            engellenecekler.append(f"<Control-F{f_no}>")
        for tus in engellenecekler:
            self.root.bind_all(tus, self.engelle)
    def engelle(self, _event=None):
        return "break"
    def _logo_yukle(self, yol: str, boyut: int):
        if not os.path.exists(yol):
            return None
        if PIL_MEVCUT:
            try:
                img = Image.open(yol).convert("RGBA")
                if img.size != (boyut, boyut):
                    img = img.resize((boyut, boyut), Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(img)
            except Exception:
                pass
        try:
            foto = tk.PhotoImage(file=yol)
            if foto.width() > boyut * 1.4:
                oran = max(2, round(foto.width() / boyut))
                foto = foto.subsample(oran, oran)
            return foto
        except Exception:
            return None
    def _bayrak_gif_yukle(self):
        kareler = []
        if not os.path.exists(BAYRAK_GIF_YOLU):
            return kareler
        if PIL_MEVCUT:
            try:
                gif = Image.open(BAYRAK_GIF_YOLU)
                for kare in ImageSequence.Iterator(gif):
                    kareler.append(ImageTk.PhotoImage(kare.convert("RGBA")))
                if len(kareler) > 1:
                    return kareler
            except Exception:
                kareler = []
        i = 0
        while True:
            try:
                kare = tk.PhotoImage(file=BAYRAK_GIF_YOLU, format=f"gif -index {i}")
                kareler.append(kare)
                i += 1
            except tk.TclError:
                break
        return kareler
    def _kilit_uyari_penceresi_olustur(self):
        t = self.tema
        w, h = 290, 74
        x = max(12, self.ekran_w - w - 22)
        y = max(12, self.ekran_h - h - 62)
        pencere = tk.Toplevel(self.root)
        pencere.overrideredirect(True)
        pencere.attributes("-topmost", True)
        pencere.protocol("WM_DELETE_WINDOW", self.engelle)
        pencere.configure(bg=t["BG_KART"])
        pencere.geometry(f"{w}x{h}+{x}+{y}")
        cerceve = tk.Frame(
            pencere, bg=t["BG_KART"], highlightbackground=t["ALTIN"], highlightthickness=2, padx=14, pady=8
        )
        cerceve.pack(fill="both", expand=True)
        baslik = tk.Label(cerceve, text="TAHTA KİLİTLENİYOR", font=("DejaVu Sans", 10, "bold"), fg=t["ALTIN"], bg=t["BG_KART"])
        baslik.pack()
        sayac = tk.Label(cerceve, text="20 saniye kaldı", font=("DejaVu Sans", 16, "bold"), fg=t["METIN"], bg=t["BG_KART"])
        sayac.pack(pady=(2, 0))
        pencere.withdraw()
        self.uyari_pencere = pencere
        self.uyari_cerceve = cerceve
        self.uyari_baslik_lbl = baslik
        self.uyari_sayac_lbl = sayac
    def _uyari_goster(self, baslik: str, kalan_sn: int, renk: str):
        if self.uyari_pencere is None:
            return
        t = self.tema
        try:
            self.uyari_pencere.configure(bg=t["BG_KART"])
            self.uyari_cerceve.config(bg=t["BG_KART"], highlightbackground=renk)
            self.uyari_baslik_lbl.config(text=baslik, fg=renk, bg=t["BG_KART"])
            self.uyari_sayac_lbl.config(text=f"{kalan_sn} saniye kaldı", fg=t["METIN"], bg=t["BG_KART"])
            if not self.uyari_pencere.winfo_viewable():
                self.uyari_pencere.deiconify()
            self.uyari_pencere.attributes("-topmost", True)
            self.uyari_pencere.lift()
        except tk.TclError:
            pass
    def _fs(self, pt: int) -> int:
        """Vestel 1080p (100%) ve Aidata 4K (200% olcekleme) icin tasmayan piksel tabanli yazi boyutu."""
        oran = max(0.75, min(1.55, self.ekran_h / 1080.0))
        if self.ekran_h >= 1800:
            oran = min(oran, 1.38)
        px = int(round(pt * (96.0 / 72.0) * oran))
        return -max(10, px)

    def _px(self, val: int) -> int:
        if self._olcek <= 1.05:
            return int(val)
        return max(int(val), int(round(val * self._olcek)))

    def _uyari_gizle(self):
        if self.uyari_pencere is None:
            return
        try:
            if self.uyari_pencere.winfo_viewable():
                self.uyari_pencere.withdraw()
        except tk.TclError:
            pass

    def _hatirlatma_kapat(self):
        if getattr(self, "hatirlatma_pencere", None) is not None:
            try:
                self.hatirlatma_pencere.destroy()
            except tk.TclError:
                pass
            self.hatirlatma_pencere = None

    def _kapanma_uzatma_kapat(self):
        if getattr(self, "kapanma_uzatma_pencere", None) is not None:
            try:
                self.kapanma_uzatma_pencere.destroy()
            except tk.TclError:
                pass
            self.kapanma_uzatma_pencere = None
            self._kapanma_uzatma_sayac_lbl = None

    def _kapanma_uzatma_penceresi_goster(self, kalan_sn: int):
        if getattr(self, "kapanma_uzatma_pencere", None) is not None:
            try:
                if self.kapanma_uzatma_pencere.winfo_exists():
                    if self._kapanma_uzatma_sayac_lbl is not None:
                        dk, sn = divmod(max(0, int(kalan_sn)), 60)
                        self._kapanma_uzatma_sayac_lbl.config(
                            text=f"Tahta {dk:02d}:{sn:02d} sonra otomatik kapatılacaktır."
                        )
                    self.kapanma_uzatma_pencere.attributes("-topmost", True)
                    self.kapanma_uzatma_pencere.lift()
                    return
            except tk.TclError:
                self.kapanma_uzatma_pencere = None

        self._uyari_sesi_cal()
        t = self.tema
        w = self._px(600)

        win = tk.Toplevel(self.root)
        win.title("Otomatik Kapanma Uyarısı — Süre Uzatma")
        win.resizable(False, False)
        win.attributes("-topmost", True)
        win.configure(bg=t["BG_KART"])

        cerceve = tk.Frame(
            win,
            bg=t["BG_KART"],
            highlightbackground=t["KIRMIZI"],
            highlightthickness=max(2, self._px(3)),
            padx=self._px(24),
            pady=self._px(18),
        )
        cerceve.pack(fill="both", expand=True)

        tk.Label(
            cerceve,
            text="OTOMATİK KAPANMA UYARISI",
            font=("DejaVu Sans", self._fs(12), "bold"),
            fg=t["KIRMIZI"],
            bg=t["BG_KART"],
        ).pack(pady=(0, self._px(4)))

        tk.Label(
            cerceve,
            text="Tahta 2 dakika içerisinde kapatılacaktır.",
            font=("DejaVu Sans", self._fs(17), "bold"),
            fg=t["METIN"],
            bg=t["BG_KART"],
            justify="center",
        ).pack(pady=(0, self._px(4)))

        dk0, sn0 = divmod(max(0, int(kalan_sn)), 60)
        sayac_lbl = tk.Label(
            cerceve,
            text=f"Tahta {dk0:02d}:{sn0:02d} sonra otomatik kapatılacaktır.",
            font=("DejaVu Sans", self._fs(13), "bold"),
            fg=t["ALTIN"],
            bg=t["BG_KART"],
        )
        sayac_lbl.pack(pady=(0, self._px(12)))
        self._kapanma_uzatma_sayac_lbl = sayac_lbl

        tk.Label(
            cerceve,
            text="Yönetici Parolası ile tahtayı kaç dakika açık tutmak istiyorsunuz?",
            font=("DejaVu Sans", self._fs(12), "bold"),
            fg=t["VURGU"],
            bg=t["BG_KART"],
            wraplength=w - self._px(48),
            justify="center",
        ).pack(pady=(0, self._px(8)))

        sure_var = tk.IntVar(value=30)
        sure_f = tk.Frame(cerceve, bg=t["BG_KART"])
        sure_f.pack(pady=(0, self._px(12)))
        for dk_sec in (15, 30, 45, 60, 90, 120):
            tk.Radiobutton(
                sure_f,
                text=f"{dk_sec} dk",
                variable=sure_var,
                value=dk_sec,
                font=("DejaVu Sans", self._fs(11), "bold"),
                fg=t["METIN"],
                bg=t["BG_KART"],
                selectcolor=t["BG_GIRIS"],
                activebackground=t["BG_KART"],
                activeforeground=t["VURGU"],
                cursor="hand2",
            ).pack(side="left", padx=self._px(6))

        giris_f = tk.Frame(cerceve, bg=t["BG_KART"])
        giris_f.pack(pady=(0, self._px(6)))
        tk.Label(
            giris_f,
            text="Yönetici Parolası:",
            font=("DejaVu Sans", self._fs(11), "bold"),
            fg=t["METIN"],
            bg=t["BG_KART"],
        ).pack(side="left", padx=(0, self._px(8)))
        sifre_v = tk.StringVar()
        sifre_e = tk.Entry(
            giris_f,
            textvariable=sifre_v,
            show="•",
            font=("DejaVu Sans", self._fs(14)),
            fg=t["METIN"],
            bg=t["BG_GIRIS"],
            insertbackground=t["METIN"],
            relief="flat",
            width=18,
            justify="center",
        )
        sifre_e.pack(side="left", ipady=self._px(5))

        hata_l = tk.Label(
            cerceve,
            text="",
            font=("DejaVu Sans", self._fs(10), "bold"),
            fg="#FCA5A5",
            bg=t["BG_KART"],
        )
        hata_l.pack(pady=(self._px(2), self._px(6)))

        def _uzat_onayla(_e=None):
            girilen = sifre_v.get()
            if yonetici_sifresi_dogru_mu(girilen, self.ayarlar) or etap_yetkili_sifresi_dogru_mu(girilen, self.ayarlar):
                secilen_dk = int(sure_var.get() or 30)
                simdi_u = self._gercek_simdi()
                self._uzatma_bitis_dt = simdi_u + timedelta(minutes=secilen_dk)
                self.kapatma_tetiklendi_bugun = False
                self._kapanma_uyari_anahtar = ""
                self._kapanma_uzatma_kapat()
                if self.kilitli:
                    self.kilidi_ac()
            else:
                sifre_v.set("")
                hata_l.config(text="Hatalı yönetici parolası! Lütfen tekrar deneyin.")
                sifre_e.focus_force()

        btn_f = tk.Frame(cerceve, bg=t["BG_KART"])
        btn_f.pack(pady=(0, self._px(6)))
        tk.Button(
            btn_f,
            text="Süreyi Uzat ve Açık Tut",
            command=_uzat_onayla,
            font=("DejaVu Sans", self._fs(12), "bold"),
            fg="#05070D",
            bg=t["YESIL"],
            activebackground="#4ADE80",
            relief="flat",
            padx=self._px(18),
            pady=self._px(7),
            cursor="hand2",
        ).pack(side="left", padx=(0, self._px(8)))

        klv_acik = {"val": False}
        klv_f = tk.Frame(cerceve, bg=t["BG_KART"])
        for satir in (
            ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "+", "!"],
            ["q", "w", "e", "r", "t", "y", "u", "ı", "o", "p", "ğ", "ü"],
            ["a", "s", "d", "f", "g", "h", "j", "k", "l", "ş", "i", "-"],
            ["z", "x", "c", "v", "b", "n", "m", "ö", "ç", "⌫", "Sil"],
        ):
            sf = tk.Frame(klv_f, bg=t["BG_KART"])
            sf.pack(pady=1)
            for tus in satir:
                if tus == "⌫":
                    cmd_k = lambda: sifre_v.set(sifre_v.get()[:-1])
                    wk = 3
                elif tus == "Sil":
                    cmd_k = lambda: sifre_v.set("")
                    wk = 4
                else:
                    cmd_k = lambda ch=tus: (sifre_v.set(sifre_v.get() + ch), sifre_e.icursor(tk.END))
                    wk = 2
                tk.Button(
                    sf, text=tus, command=cmd_k, font=("DejaVu Sans", 10, "bold"),
                    fg=t["METIN"], bg=t["BG_GIRIS"], activebackground=t["VURGU"],
                    activeforeground="#05070D", relief="flat", width=wk, pady=3, cursor="hand2"
                ).pack(side="left", padx=1)

        def _klv_toggle():
            klv_acik["val"] = not klv_acik["val"]
            if klv_acik["val"]:
                klv_f.pack(pady=(self._px(6), 0))
                klv_btn.config(text="Klavyeyi Gizle")
            else:
                klv_f.pack_forget()
                klv_btn.config(text="Ekran Klavyesi")
            win.update_idletasks()
            rw2 = max(w, win.winfo_reqwidth() + self._px(24))
            rh2 = win.winfo_reqheight() + self._px(16)
            win.geometry(f"{rw2}x{rh2}+{max(12, (self.ekran_w - rw2)//2)}+{max(12, (self.ekran_h - rh2)//2)}")

        klv_btn = tk.Button(
            btn_f,
            text="Ekran Klavyesi",
            command=_klv_toggle,
            font=("DejaVu Sans", self._fs(11), "bold"),
            fg=t["METIN"],
            bg=t["BG_GIRIS"],
            relief="flat",
            padx=self._px(12),
            pady=self._px(7),
            cursor="hand2",
        )
        klv_btn.pack(side="left")

        sifre_e.bind("<Return>", _uzat_onayla)
        sifre_e.bind("<KP_Enter>", _uzat_onayla)
        win.protocol("WM_DELETE_WINDOW", self.engelle)
        win.update_idletasks()
        rw = max(w, win.winfo_reqwidth() + self._px(24))
        rh = win.winfo_reqheight() + self._px(16)
        win.geometry(f"{rw}x{rh}+{max(12, (self.ekran_w - rw)//2)}+{max(12, (self.ekran_h - rh)//2)}")
        win.lift()
        win.focus_force()
        sifre_e.focus_force()
        self.kapanma_uzatma_pencere = win

    def _uyari_wav_hazirla(self) -> str:
        """Harici dosya gerektirmeden yumusak, net iki tonlu bildirim zil sesi (.wav) uretir."""
        wav_yol = os.path.join(tempfile.gettempdir(), "akilli_tahta_uyari_sesi_v1.wav")
        if os.path.exists(wav_yol) and os.path.getsize(wav_yol) > 1000:
            return wav_yol
        try:
            sr = 22050
            # Iki tonlu net bildirim sesi: A5 (880 Hz) -> D6 (1174.66 Hz), kisa tekrar
            notalar = [
                (880.0, 0.18, 0.48),
                (0.0, 0.05, 0.0),
                (1174.66, 0.28, 0.52),
                (0.0, 0.10, 0.0),
                (880.0, 0.18, 0.45),
                (0.0, 0.05, 0.0),
                (1174.66, 0.32, 0.50),
            ]
            buf = bytearray()
            for frek, sure, genlik in notalar:
                n_ornek = int(sr * sure)
                for i in range(n_ornek):
                    if frek <= 0.0:
                        val = 0
                    else:
                        t_s = i / sr
                        # Yumusak giris (15 ms) + dogal sonumleme
                        giris = min(1.0, i / max(1, int(sr * 0.015)))
                        cikis = math.exp(-3.2 * (t_s / max(0.05, sure)))
                        dalga = (
                            0.78 * math.sin(2.0 * math.pi * frek * t_s)
                            + 0.22 * math.sin(2.0 * math.pi * (frek * 2.0) * t_s)
                        )
                        val = int(max(-32767, min(32767, 32767 * genlik * giris * cikis * dalga)))
                    buf.extend(struct.pack("<h", val))
            with wave.open(wav_yol, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes(bytes(buf))
            return wav_yol
        except Exception:
            return ""

    def _uyari_sesi_cal(self):
        """Ders sonu uyari kutusu acildiginda arka planda bildirim sesi calar."""
        def _cal():
            wav_yol = self._uyari_wav_hazirla()
            calindi = False
            if os.name == "nt":
                try:
                    import winsound
                    if wav_yol and os.path.exists(wav_yol):
                        winsound.PlaySound(wav_yol, winsound.SND_FILENAME | winsound.SND_ASYNC)
                    else:
                        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
                    calindi = True
                except Exception:
                    calindi = False
            else:
                if wav_yol and os.path.exists(wav_yol):
                    for cmd in (
                        ["paplay", wav_yol],
                        ["pw-play", wav_yol],
                        ["aplay", "-q", wav_yol],
                    ):
                        if shutil.which(cmd[0]):
                            try:
                                r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
                                if r.returncode == 0:
                                    calindi = True
                                    break
                            except (OSError, subprocess.SubprocessError):
                                continue
                if not calindi and shutil.which("canberra-gtk-play"):
                    try:
                        r = subprocess.run(
                            ["canberra-gtk-play", "-i", "bell"],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            timeout=4,
                        )
                        if r.returncode == 0:
                            calindi = True
                    except (OSError, subprocess.SubprocessError):
                        pass
            if not calindi:
                try:
                    self.root.after(0, self.root.bell)
                except Exception:
                    pass
        threading.Thread(target=_cal, daemon=True).start()

    def _ders_sonu_hatirlatma_goster(self, ilk_mi: bool = True, kalan_sn_etiket: int = 180):
        self._hatirlatma_kapat()
        self._uyari_sesi_cal()
        t = self.tema
        w = self._px(540)

        win = tk.Toplevel(self.root)
        win.title("Ders Sonu Hatırlatması")
        win.resizable(False, False)
        win.attributes("-topmost", True)
        win.configure(bg=t["BG_KART"])

        cerceve = tk.Frame(
            win,
            bg=t["BG_KART"],
            highlightbackground=t["ALTIN"],
            highlightthickness=max(2, self._px(3)),
            padx=self._px(24),
            pady=self._px(18),
        )
        cerceve.pack(fill="both", expand=True)

        if ilk_mi:
            mesaj_metin = "Tahta 3 dakika sonra kilitlenecektir."
        elif kalan_sn_etiket >= 60:
            mesaj_metin = "Tahta 1 dakika sonra kilitlenecektir."
        else:
            mesaj_metin = "Tahta 30 saniye sonra kilitlenecektir."

        tk.Label(
            cerceve,
            text="DERS SONU HATIRLATMASI",
            font=("DejaVu Sans", self._fs(11), "bold"),
            fg=t["ALTIN"],
            bg=t["BG_KART"],
        ).pack(pady=(0, self._px(6)))

        tk.Label(
            cerceve,
            text=mesaj_metin,
            font=("DejaVu Sans", self._fs(16), "bold"),
            fg=t["METIN"],
            bg=t["BG_KART"],
            wraplength=w - self._px(56),
            justify="center",
        ).pack(pady=(0, self._px(12)))

        secim_var = tk.IntVar(value=0)
        if ilk_mi:
            rf = tk.Frame(cerceve, bg=t["BG_KART"])
            rf.pack(pady=(0, self._px(14)))
            tk.Radiobutton(
                rf,
                text="1 dakika kala hatırlat",
                variable=secim_var,
                value=60,
                font=("DejaVu Sans", self._fs(12), "bold"),
                fg=t["METIN"],
                bg=t["BG_KART"],
                selectcolor=t["BG_GIRIS"],
                activebackground=t["BG_KART"],
                activeforeground=t["VURGU"],
                cursor="hand2",
            ).pack(anchor="w", pady=self._px(3))
            tk.Radiobutton(
                rf,
                text="30 saniye kala hatırlat",
                variable=secim_var,
                value=30,
                font=("DejaVu Sans", self._fs(12), "bold"),
                fg=t["METIN"],
                bg=t["BG_KART"],
                selectcolor=t["BG_GIRIS"],
                activebackground=t["BG_KART"],
                activeforeground=t["VURGU"],
                cursor="hand2",
            ).pack(anchor="w", pady=self._px(3))

        etkilesim = {"yapildi": False, "after_id": None}

        def _zamanlayici_iptal(_e=None):
            etkilesim["yapildi"] = True
            if etkilesim["after_id"] is not None:
                try:
                    win.after_cancel(etkilesim["after_id"])
                except tk.TclError:
                    pass
                etkilesim["after_id"] = None

        def _oto_kapat():
            etkilesim["after_id"] = None
            if etkilesim["yapildi"]:
                return
            # 30 sn icinde tiklama yapilmadi: bu ders bir daha cikmasin
            self._hatirlatma_ek_sn = 0
            self._hatirlatma_ek_gosterildi = True
            self._hatirlatma_kapat()

        def _tamam():
            _zamanlayici_iptal()
            if ilk_mi:
                self._hatirlatma_ek_sn = int(secim_var.get() or 0)
            self._hatirlatma_kapat()

        tk.Button(
            cerceve,
            text="Tamam",
            command=_tamam,
            font=("DejaVu Sans", self._fs(12), "bold"),
            fg=t["BG_ANA"],
            bg=t["VURGU"],
            activebackground="#7DD3FC",
            activeforeground=t["BG_ANA"],
            relief="flat",
            padx=self._px(28),
            pady=self._px(7),
            cursor="hand2",
        ).pack()

        win.protocol("WM_DELETE_WINDOW", _tamam)
        win.bind("<Return>", lambda _e: _tamam())
        win.bind("<Escape>", lambda _e: _tamam())
        win.bind("<Button-1>", _zamanlayici_iptal, add="+")
        win.bind("<Key>", _zamanlayici_iptal, add="+")
        win.update_idletasks()
        rw = max(w, win.winfo_reqwidth() + self._px(24))
        rh = max(self._px(220 if ilk_mi else 160), win.winfo_reqheight() + self._px(16))
        x = max(12, (self.ekran_w - rw) // 2)
        y = max(12, (self.ekran_h - rh) // 2)
        win.geometry(f"{rw}x{rh}+{x}+{y}")
        win.lift()
        win.focus_force()
        etkilesim["after_id"] = win.after(30000, _oto_kapat)
        self.hatirlatma_pencere = win
    def _kayan_durum_dosyasi(self) -> str:
        return os.path.join(tempfile.gettempdir(), "akilli_tahta_kayan_durum.json")
    def _kayan_ilk_gorulme_yukle(self) -> dict:
        if self._kayan_ilk_gorulme:
            return self._kayan_ilk_gorulme
        yol = self._kayan_durum_dosyasi()
        if os.path.exists(yol):
            try:
                veri = json.load(open(yol, "r", encoding="utf-8"))
                if isinstance(veri, dict):
                    self._kayan_ilk_gorulme = veri
            except Exception:
                pass
        return self._kayan_ilk_gorulme
    def _kayan_ilk_gorulme_kaydet(self):
        try:
            with open(self._kayan_durum_dosyasi(), "w", encoding="utf-8") as f:
                json.dump(self._kayan_ilk_gorulme, f)
        except OSError:
            pass
    def _kayan_yazi_penceresi_olustur(self):
        h = int(round(72 * min(1.5, self._olcek)))
        self._kayan_h = h
        y = max(0, self.ekran_h - h)
        pencere = tk.Toplevel(self.root)
        pencere.overrideredirect(True)
        pencere.attributes("-topmost", True)
        pencere.protocol("WM_DELETE_WINDOW", self.engelle)
        pencere.configure(bg="#0B1120")
        pencere.geometry(f"{self.ekran_w}x{h}+0+{y}")
        tuval = tk.Canvas(
            pencere,
            width=self.ekran_w,
            height=h,
            bg="#0B1120",
            highlightthickness=0,
            bd=0,
        )
        tuval.pack(fill="both", expand=True)
        serit_h = max(4, int(round(4 * min(1.5, self._olcek))))
        tuval.create_rectangle(0, 0, self.ekran_w, serit_h, fill="#F59E0B", outline="")
        tuval.create_rectangle(0, h - serit_h, self.ekran_w, h, fill="#F59E0B", outline="")
        kayan_font = ("DejaVu Sans", self._fs(24), "bold")
        golge_id = tuval.create_text(
            self.ekran_w + 42,
            (h // 2) + 2,
            text="",
            anchor="w",
            font=kayan_font,
            fill="#000000",
        )
        metin_id = tuval.create_text(
            self.ekran_w + 40,
            (h // 2),
            text="",
            anchor="w",
            font=kayan_font,
            fill="#FFF7CC",
        )
        pencere.withdraw()
        self.kayan_pencere = pencere
        self.kayan_tuval = tuval
        self.kayan_golge_id = golge_id
        self.kayan_metin_id = metin_id
        self._kayan_x = float(self.ekran_w + 40)
        self._kayan_son_geo = ""
        self._kayan_son_lift_ts = 0.0
    def _kayan_yazi_durumu_guncelle(self, simdi_dt: datetime = None):
        if self.kayan_pencere is None:
            return
        simdi = simdi_dt or datetime.now()
        anahtar, metin, sure_sn = aktif_kayan_yazi_coz(self.ayarlar, simdi)
        goster_uygun, _beklemede = ortama_ve_zamana_uygun_mu(
            simdi,
            self.ayarlar,
            self.ayarlar.get("yayin_ortami", "her_zaman"),
            self.ayarlar.get("yayin_baslangic", ""),
            self.ayarlar.get("yayin_bitis", ""),
            self.ayarlar.get("yayin_bitis_modu", "tarih_saat"),
            tekrar_tipi=self.ayarlar.get("tekrar_tipi", "tek_sefer"),
            tekrar_gunler=self.ayarlar.get("tekrar_gunler") or [],
            gunluk_bas_saat=self.ayarlar.get("gunluk_bas_saat", ""),
            gunluk_bit_saat=self.ayarlar.get("gunluk_bit_saat", ""),
        )
        if not goster_uygun:
            metin = ""

        if metin and sure_sn is not None:
            simdi_ts = _time.monotonic()
            kayitlar = self._kayan_ilk_gorulme_yukle()
            durum_kaydi = kayitlar.get(anahtar)
            if not isinstance(durum_kaydi, dict):
                durum_kaydi = {"gecen_sn": 0.0, "son_ts": simdi_ts}
            fark = max(0.0, min(5.0, simdi_ts - float(durum_kaydi.get("son_ts", simdi_ts))))
            durum_kaydi["gecen_sn"] = float(durum_kaydi.get("gecen_sn", 0.0)) + fark
            durum_kaydi["son_ts"] = simdi_ts
            kayitlar[anahtar] = durum_kaydi
            self._kayan_ilk_gorulme_kaydet()
            if durum_kaydi["gecen_sn"] >= sure_sn:
                metin = ""
        elif anahtar and not goster_uygun:
            # Beklemeye alindiginda son zaman damgasini dondur (derse/tenefuse donunce kaldigi yerden devam etsin)
            kayitlar = self._kayan_ilk_gorulme_yukle()
            if isinstance(kayitlar.get(anahtar), dict):
                kayitlar[anahtar]["son_ts"] = _time.monotonic()
                self._kayan_ilk_gorulme_kaydet()

        try:
            if metin:
                if anahtar != self._aktif_kayan_anahtar or metin != self._aktif_kayan_metin:
                    self._aktif_kayan_anahtar = anahtar
                    self._aktif_kayan_metin = metin
                    yazi = f"📢   {metin}   "
                    self.kayan_tuval.itemconfig(self.kayan_golge_id, text=yazi)
                    self.kayan_tuval.itemconfig(self.kayan_metin_id, text=yazi)
                    self._kayan_x = float(self.ekran_w + 30)
                    self.kayan_tuval.coords(self.kayan_golge_id, self._kayan_x + 2, (self._kayan_h // 2) + 2)
                    self.kayan_tuval.coords(self.kayan_metin_id, self._kayan_x, self._kayan_h // 2)
                h_band = int(getattr(self, "_kayan_h", 72))
                if self.kilitli:
                    # Kilit ekranında konum sabit en alttadır ve değişmez
                    y_pos = max(0, self.ekran_h - h_band)
                else:
                    konum = (self.ayarlar.get("kayan_yazi_konum") or "alt").strip().lower()
                    ofset_ham = int(self.ayarlar.get("kayan_yazi_ofset_px") or 0)
                    if konum == "alt" and ofset_ham == 0 and self.ekran_h >= 1800:
                        ofset_px = -int(round(56 * self._olcek))
                    else:
                        ofset_px = int(round(ofset_ham * self._olcek))
                    if konum == "ust":
                        y_pos = 0
                    elif konum == "orta":
                        y_pos = max(0, (self.ekran_h - h_band) // 2)
                    else:
                        y_pos = max(0, self.ekran_h - h_band)
                    y_pos = max(0, min(self.ekran_h - h_band, y_pos + ofset_px))
                hedef_geo = f"{self.ekran_w}x{h_band}+0+{y_pos}"
                if getattr(self, "_kayan_son_geo", "") != hedef_geo:
                    self._kayan_son_geo = hedef_geo
                    self.kayan_pencere.geometry(hedef_geo)
                if not self.kayan_pencere.winfo_viewable():
                    self.kayan_pencere.deiconify()
                    self.kayan_pencere.attributes("-topmost", True)
                    self.kayan_pencere.lift()
                m_hash = hashlib.sha256(metin.encode("utf-8")).hexdigest()[:12]
                if m_hash != self._son_raporlanan_mesaj_hash:
                    self._son_raporlanan_mesaj_hash = m_hash
                    telemetri_olay_gonder(self.ayarlar, "MESAJ", "Yayınlandı", m_hash, metin[:80], self.kilitli)
            else:
                self._aktif_kayan_metin = ""
                if self.kayan_pencere.winfo_viewable():
                    self.kayan_pencere.withdraw()
        except tk.TclError:
            pass
    def _kayan_yazi_animasyon(self):
        if self.kayan_pencere is not None and self._aktif_kayan_metin:
            try:
                if self.kayan_pencere.winfo_viewable():
                    self._kayan_x -= 3.2
                    tahmini_genislik = max(300, len(self._aktif_kayan_metin) * 19 + 120)
                    if self._kayan_x < -tahmini_genislik:
                        self._kayan_x = float(self.ekran_w + 30)
                    ix = int(self._kayan_x)
                    self.kayan_tuval.coords(self.kayan_golge_id, ix + 2, (self._kayan_h // 2) + 2)
                    self.kayan_tuval.coords(self.kayan_metin_id, ix, self._kayan_h // 2)
            except tk.TclError:
                pass
        self.root.after(33, self._kayan_yazi_animasyon)
    def _arayuzu_olustur(self):
        t = self.tema
        logo_boyut = max(180, min(520, int(min(self.ekran_w, self.ekran_h) * 0.27)))
        self._okul_logo_img = self._logo_yukle(OKUL_LOGO_YOLU, logo_boyut)
        self._bolum_logo_img = self._logo_yukle(BOLUM_LOGO_YOLU, logo_boyut)
        self._bayrak_kareleri = self._bayrak_gif_yukle()
        self.ust_cerceve = tk.Frame(self.root, bg=t["BG_ANA"])
        self.ust_cerceve.pack(side="top", fill="x", pady=(8, 4))
        if self._bayrak_kareleri:
            self.bayrak_etiket = tk.Label(self.ust_cerceve, image=self._bayrak_kareleri[0], bg=t["BG_ANA"], bd=0)
            self.bayrak_etiket.pack(pady=(0, 4))
        else:
            self.bayrak_etiket = tk.Label(self.ust_cerceve, text="", bg=t["BG_ANA"])
            self.bayrak_etiket.pack()
        self.okul_baslik_lbl = tk.Label(
            self.ust_cerceve, text=OKUL_ADI, font=("DejaVu Sans", self._fs(21), "bold"), fg=t["METIN"], bg=t["BG_ANA"]
        )
        self.okul_baslik_lbl.pack()
        self.bolum_baslik_lbl = tk.Label(
            self.ust_cerceve, text=BOLUM_ADI, font=("DejaVu Sans", self._fs(14), "bold"), fg=t["VURGU"], bg=t["BG_ANA"]
        )
        self.bolum_baslik_lbl.pack(pady=(2, 0))
        self.orta_cerceve = tk.Frame(self.root, bg=t["BG_ANA"])
        self.orta_cerceve.pack(expand=True, fill="both", padx=34, pady=2)
        self.orta_cerceve.columnconfigure(0, weight=1, uniform="logo_sutun")
        self.orta_cerceve.columnconfigure(1, weight=2)
        self.orta_cerceve.columnconfigure(2, weight=1, uniform="logo_sutun")
        self.orta_cerceve.rowconfigure(0, weight=1)
        # SOL SÜTUN: OKUL LOGOSU
        self.sol_panel = tk.Frame(self.orta_cerceve, bg=t["BG_ANA"])
        self.sol_panel.grid(row=0, column=0, sticky="nsew", padx=(6, 12))
        self.sol_ic = tk.Frame(self.sol_panel, bg=t["BG_ANA"])
        self.sol_ic.place(relx=0.5, rely=0.5, anchor="center")
        self.sol_logo_lbl = tk.Label(self.sol_ic, image=self._okul_logo_img, bg=t["BG_ANA"], bd=0)
        if self._okul_logo_img:
            self.sol_logo_lbl.pack()
        self.sol_yazi_lbl = tk.Label(
            self.sol_ic, text="Beyoğlu / Ayşe Ege MTAL", font=("DejaVu Sans", self._fs(13), "bold"), fg=t["METIN"], bg=t["BG_ANA"],
            wraplength=max(220, int(self.ekran_w * 0.21)), justify="center"
        )
        self.sol_yazi_lbl.pack(pady=(10, 0))
        # ORTA SÜTUN: SAAT, GERİ SAYIM VE YÖNETİCİ GİRİŞİ
        self.merkez_panel = tk.Frame(self.orta_cerceve, bg=t["BG_ANA"])
        self.merkez_panel.grid(row=0, column=1, sticky="nsew", padx=8)
        self.merkez_ic = tk.Frame(
            self.merkez_panel, bg=t["BG_KART"], highlightbackground=t["KENAR"], highlightthickness=1, padx=34, pady=20
        )
        self.merkez_ic.place(relx=0.5, rely=0.5, anchor="center")
        self.durum_rozet = tk.Label(
            self.merkez_ic,
            text="TENEFFÜS ARASI — TAHTA KİLİTLİ",
            font=("DejaVu Sans", self._fs(13), "bold"),
            fg="#FFFFFF",
            bg=t["KIRMIZI"],
            padx=16,
            pady=5,
        )
        self.durum_rozet.pack(pady=(0, 10))
        self.saat_etiket = tk.Label(
            self.merkez_ic, text="00:00:00", font=("DejaVu Sans", self._fs(46), "bold"), fg=t["METIN"], bg=t["BG_KART"]
        )
        self.saat_etiket.pack()
        self.kalan_etiket = tk.Label(
            self.merkez_ic,
            text="Ders saatinde kilit otomatik olarak açılacaktır.",
            font=("DejaVu Sans", self._fs(14), "bold"),
            fg=t["VURGU"],
            bg=t["BG_KART"],
        )
        self.kalan_etiket.pack(pady=(4, 14))
        self.ayirici = tk.Frame(self.merkez_ic, bg=t["KENAR"], height=1)
        self.ayirici.pack(fill="x", pady=(0, 12))
        self.sifre_baslik_lbl = tk.Label(
            self.merkez_ic,
            text="Yönetici Şifresi ile Kilit Açma / Ayarlar",
            font=("DejaVu Sans", self._fs(12), "bold"),
            fg=t["METIN"],
            bg=t["BG_KART"],
        )
        self.sifre_baslik_lbl.pack(pady=(0, 8))
        self.giris_satir = tk.Frame(self.merkez_ic, bg=t["BG_KART"])
        self.giris_satir.pack(pady=(0, 6))
        self.sifre_var = tk.StringVar()
        self.sifre_giris = tk.Entry(
            self.giris_satir,
            textvariable=self.sifre_var,
            show="•",
            font=("DejaVu Sans", self._fs(17)),
            fg=t["METIN"],
            bg=t["BG_GIRIS"],
            insertbackground=t["METIN"],
            relief="flat",
            width=16,
            justify="center",
        )
        self.sifre_giris.pack(side="left", ipady=7, padx=(0, 8))
        self.sifre_giris.bind("<Return>", lambda _e: self.sifre_ile_ac())
        self.sifre_giris.bind("<KP_Enter>", lambda _e: self.sifre_ile_ac())
        self.ac_btn = tk.Button(
            self.giris_satir,
            text="Kilidi Aç",
            command=self.sifre_ile_ac,
            font=("DejaVu Sans", self._fs(12), "bold"),
            fg=t["BG_ANA"],
            bg=t["VURGU"],
            activebackground="#7DD3FC",
            activeforeground=t["BG_ANA"],
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
        )
        self.ac_btn.pack(side="left", padx=(0, 6))
        self.yonetici_btn = tk.Button(
            self.giris_satir,
            text="Yönetici Paneli",
            command=self.yonetici_paneli_ac,
            font=("DejaVu Sans", self._fs(12), "bold"),
            fg=t["METIN"],
            bg=t["BG_GIRIS"],
            activebackground=t["KENAR"],
            activeforeground=t["METIN"],
            relief="flat",
            padx=12,
            pady=7,
            cursor="hand2",
        )
        self.yonetici_btn.pack(side="left")
        self.klavye_btn = tk.Button(
            self.merkez_ic,
            text="Ekran Klavyesini Göster",
            command=self._klavye_degistir,
            font=("DejaVu Sans", self._fs(11)),
            fg=t["METIN"],
            bg=t["BG_GIRIS"],
            activebackground=t["KENAR"],
            activeforeground=t["METIN"],
            relief="flat",
            padx=14,
            pady=4,
            cursor="hand2",
        )
        self.klavye_btn.pack(pady=(4, 4))
        self.sinif_tanimla_btn = tk.Button(
            self.merkez_ic,
            text="Sınıf Adı Tanımla (Öğle Arası)",
            command=self.sinif_adi_tanimla_ac,
            font=("DejaVu Sans", self._fs(11), "bold"),
            fg="#05070D",
            bg=t["ALTIN"],
            activebackground="#FCD34D",
            activeforeground="#05070D",
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2",
        )
        self.hata_etiket = tk.Label(
            self.merkez_ic, text="", font=("DejaVu Sans", self._fs(11), "bold"), fg="#FCA5A5", bg=t["BG_KART"]
        )
        self.hata_etiket.pack(pady=(2, 0))
        self.klavye_cerceve = tk.Frame(self.merkez_ic, bg=t["BG_KART"])
        self._ekran_klavyesi_olustur()
        # SAĞ SÜTUN: BÖLÜM LOGOSU
        self.sag_panel = tk.Frame(self.orta_cerceve, bg=t["BG_ANA"])
        self.sag_panel.grid(row=0, column=2, sticky="nsew", padx=(12, 6))
        self.sag_ic = tk.Frame(self.sag_panel, bg=t["BG_ANA"])
        self.sag_ic.place(relx=0.5, rely=0.5, anchor="center")
        self.sag_logo_lbl = tk.Label(self.sag_ic, image=self._bolum_logo_img, bg=t["BG_ANA"], bd=0)
        if self._bolum_logo_img:
            self.sag_logo_lbl.pack()
        self.sag_yazi_lbl = tk.Label(
            self.sag_ic, text="Bilişim Teknolojileri Alanı", font=("DejaVu Sans", self._fs(13), "bold"), fg=t["METIN"], bg=t["BG_ANA"],
            wraplength=max(220, int(self.ekran_w * 0.21)), justify="center"
        )
        self.sag_yazi_lbl.pack(pady=(10, 0))
        # ALT BÖLÜM: ZEKA BİLMECESİ + MEB GÜN/SÖZ BANDI + © 2026 TELİF
        self.alt_cerceve = tk.Frame(self.root, bg=t["BG_ANA"])
        self.alt_cerceve.pack(side="bottom", fill="x", padx=54, pady=(2, 82))
        self.bilmece_kart = tk.Frame(
            self.alt_cerceve, bg=t["BG_BILMECE"], highlightbackground=t["KENAR"], highlightthickness=1, padx=22, pady=10
        )
        self.bilmece_kart.pack(fill="x", pady=(0, 8))
        self.bilmece_soru_etiket = tk.Label(
            self.bilmece_kart,
            text="",
            font=("DejaVu Sans", self._fs(13), "bold"),
            fg=t["METIN"],
            bg=t["BG_BILMECE"],
            wraplength=max(700, int(self.ekran_w * 0.82)),
            justify="center",
        )
        self.bilmece_soru_etiket.pack()
        self.bilmece_cevap_etiket = tk.Label(
            self.bilmece_kart,
            text="",
            font=("DejaVu Sans", self._fs(12), "bold"),
            fg=t["ALT_METIN"],
            bg=t["BG_BILMECE"],
            wraplength=max(700, int(self.ekran_w * 0.82)),
            justify="center",
        )
        self.bilmece_cevap_etiket.pack(pady=(4, 0))
        self.soz_kart = tk.Frame(
            self.alt_cerceve, bg=t["BG_SOZ"], highlightbackground=t["KENAR"], highlightthickness=1, padx=20, pady=8
        )
        self.soz_kart.pack(fill="x", pady=(0, 8))
        self.gun_baslik_etiket = tk.Label(
            self.soz_kart, text="", font=("DejaVu Sans", self._fs(11), "bold"), fg=t["KIRMIZI"], bg=t["BG_SOZ"]
        )
        self.gun_mesaj_etiket = tk.Label(
            self.soz_kart,
            text="",
            font=("DejaVu Sans", self._fs(13), "italic"),
            fg=t["METIN"],
            bg=t["BG_SOZ"],
            wraplength=max(700, int(self.ekran_w * 0.82)),
            justify="center",
        )
        self.gun_mesaj_etiket.pack()
        self._gunun_mesajini_guncelle(self.son_tarih)
        self.duyuru_kart = tk.Frame(
            self.alt_cerceve, bg=t["BG_KART"], highlightbackground=t["ALTIN"], highlightthickness=2, padx=24, pady=10
        )
        self.duyuru_etiket = tk.Label(
            self.duyuru_kart,
            text="",
            font=("DejaVu Sans", self._fs(17), "bold"),
            fg=t["ALTIN"],
            bg=t["BG_KART"],
            wraplength=max(760, int(self.ekran_w * 0.84)),
            justify="center",
        )
        self.duyuru_etiket.pack()
        self.telif_lbl = tk.Label(
            self.alt_cerceve, text=TELIF_METNI, font=("DejaVu Sans", self._fs(11), "bold"), fg=t["ALT_METIN"], bg=t["BG_ANA"]
        )
        self.telif_lbl.pack()
        self._duyuru_gorunumunu_guncelle()
        self.acilis_uyari_kart = tk.Frame(
            self.root, bg=t["BG_KART"], highlightbackground=t["YESIL"], highlightthickness=2, padx=16, pady=8
        )
        self.acilis_uyari_baslik = tk.Label(
            self.acilis_uyari_kart, text="TAHTA AÇILIYOR", font=("DejaVu Sans", 10, "bold"), fg=t["YESIL"], bg=t["BG_KART"]
        )
        self.acilis_uyari_baslik.pack()
        self.acilis_uyari_sayac = tk.Label(
            self.acilis_uyari_kart, text="20 saniye kaldı", font=("DejaVu Sans", self._fs(15), "bold"), fg=t["METIN"], bg=t["BG_KART"]
        )
        self.acilis_uyari_sayac.pack()
    def temayi_uygula(self, tema_adi: str):
        if tema_adi not in TEMALAR:
            return
        self.tema = TEMALAR[tema_adi]
        t = self.tema
        self.root.configure(bg=t["BG_ANA"])
        for w in (
            self.ust_cerceve, self.bayrak_etiket, self.okul_baslik_lbl, self.bolum_baslik_lbl,
            self.orta_cerceve, self.sol_panel, self.sol_ic, self.sol_logo_lbl, self.sol_yazi_lbl,
            self.merkez_panel, self.sag_panel, self.sag_ic, self.sag_logo_lbl, self.sag_yazi_lbl,
            self.alt_cerceve, self.telif_lbl,
        ):
            w.configure(bg=t["BG_ANA"])
        self.okul_baslik_lbl.configure(fg=t["METIN"])
        self.bolum_baslik_lbl.configure(fg=t["VURGU"])
        self.sol_yazi_lbl.configure(fg=t["METIN"])
        self.sag_yazi_lbl.configure(fg=t["METIN"])
        self.telif_lbl.configure(fg=t["ALT_METIN"])
        self.merkez_ic.configure(bg=t["BG_KART"], highlightbackground=t["KENAR"])
        self.durum_rozet.configure(bg=t["KIRMIZI"])
        self.saat_etiket.configure(bg=t["BG_KART"], fg=t["METIN"])
        self.kalan_etiket.configure(bg=t["BG_KART"], fg=t["VURGU"])
        self.ayirici.configure(bg=t["KENAR"])
        self.sifre_baslik_lbl.configure(bg=t["BG_KART"], fg=t["METIN"])
        self.giris_satir.configure(bg=t["BG_KART"])
        self.sifre_giris.configure(bg=t["BG_GIRIS"], fg=t["METIN"], insertbackground=t["METIN"])
        self.ac_btn.configure(bg=t["VURGU"], fg=t["BG_ANA"])
        self.yonetici_btn.configure(bg=t["BG_GIRIS"], fg=t["METIN"], activebackground=t["KENAR"])
        self.klavye_btn.configure(bg=t["BG_GIRIS"], fg=t["METIN"], activebackground=t["KENAR"])
        self.hata_etiket.configure(bg=t["BG_KART"])
        self.klavye_cerceve.configure(bg=t["BG_KART"])
        for satir_f in self.klavye_cerceve.winfo_children():
            satir_f.configure(bg=t["BG_KART"])
            for btn in satir_f.winfo_children():
                btn.configure(bg=t["BG_GIRIS"], fg=t["METIN"], activebackground=t["VURGU"])
        self.bilmece_kart.configure(bg=t["BG_BILMECE"], highlightbackground=t["KENAR"])
        self.bilmece_soru_etiket.configure(bg=t["BG_BILMECE"], fg=t["METIN"])
        self.bilmece_cevap_etiket.configure(bg=t["BG_BILMECE"])
        self.soz_kart.configure(bg=t["BG_SOZ"], highlightbackground=t["KENAR"])
        self.gun_baslik_etiket.configure(bg=t["BG_SOZ"])
        self.gun_mesaj_etiket.configure(bg=t["BG_SOZ"], fg=t["METIN"])
        self.duyuru_kart.configure(bg=t["BG_KART"], highlightbackground=t["ALTIN"])
        self.duyuru_etiket.configure(bg=t["BG_KART"], fg=t["ALTIN"])
        self.acilis_uyari_kart.configure(bg=t["BG_KART"], highlightbackground=t["YESIL"])
        self.acilis_uyari_baslik.configure(bg=t["BG_KART"], fg=t["YESIL"])
        self.acilis_uyari_sayac.configure(bg=t["BG_KART"], fg=t["METIN"])
    # ==========================================================================
    # KAPSAMLI YÖNETİCİ AYAR PANELİ (SEKMELİ)
    # ==========================================================================
    def yonetici_paneli_ac(self):
        girilen = self.sifre_var.get()
        if not yonetici_sifresi_dogru_mu(girilen, self.ayarlar):
            self.sifre_var.set("")
            self.hata_etiket.config(text="Yönetici paneli için doğru yönetici şifresini girin!")
            return
        dogrulanan_sifre = girilen
        self.sifre_var.set("")
        self.hata_etiket.config(text="")
        if self.yonetici_pencere is not None and self.yonetici_pencere.winfo_exists():
            self.yonetici_pencere.lift()
            return
        t = self.tema
        # Kilit ekranının (overrideredirect) üzerinde kesin görünmesi için pencere içi katman
        pw = max(920, min(self.ekran_w - 24, int(self.ekran_w * 0.94)))
        ph = max(640, min(self.ekran_h - 24, int(self.ekran_h * 0.92)))
        katman = tk.Frame(self.root, bg=t["BG_ANA"])
        katman.place(relx=0, rely=0, relwidth=1, relheight=1)
        katman.lift()
        self.yonetici_pencere = katman
        win = tk.Frame(
            katman,
            bg=t["BG_ANA"],
            highlightbackground=t["VURGU"],
            highlightthickness=2,
        )
        win.place(relx=0.5, rely=0.5, anchor="center", width=pw, height=ph)
        def paneli_kapat():
            try:
                katman.destroy()
            except tk.TclError:
                pass
            self.yonetici_pencere = None
            if self.kilitli:
                self._en_uste_zorla()
                self._global_yakala()
        # ÜST BAŞLIK
        ust_bar = tk.Frame(win, bg=t["BG_ANA"])
        ust_bar.pack(side="top", fill="x", padx=22, pady=(14, 6))
        tk.Label(
            ust_bar,
            text=f"YÖNETİCİ AYAR PANELİ  •  v{SURUM}",
            font=("DejaVu Sans", 18, "bold"),
            fg=t["VURGU"],
            bg=t["BG_ANA"],
        ).pack(side="left")
        tk.Label(
            ust_bar,
            text=f"Aktif Oturum: {self.aktif_kullanici}",
            font=("DejaVu Sans", 11, "bold"),
            fg=t["YESIL"],
            bg=t["BG_ANA"],
        ).pack(side="right", pady=(4, 0))
        # SEKME BUTONLARI
        sekme_bar = tk.Frame(win, bg=t["BG_ANA"])
        sekme_bar.pack(side="top", fill="x", padx=22, pady=(0, 8))
        # ALT BUTON ÇUBUĞU (Her zaman görünür kalması için içerikten önce side="bottom" ile sabitlenir)
        alt_bar = tk.Frame(win, bg=t["BG_ANA"])
        alt_bar.pack(side="bottom", fill="x", padx=22, pady=(6, 14))
        durum_lbl = tk.Label(alt_bar, text="", font=("DejaVu Sans", 12, "bold"), fg=t["YESIL"], bg=t["BG_ANA"])
        durum_lbl.pack(pady=(0, 8))
        btn_satir = tk.Frame(alt_bar, bg=t["BG_ANA"])
        btn_satir.pack()
        # ORTA KAYDIRILABİLİR İÇERİK ALANI
        dis_cerceve = tk.Frame(win, bg=t["BG_KART"], highlightbackground=t["KENAR"], highlightthickness=1)
        dis_cerceve.pack(side="top", fill="both", expand=True, padx=22, pady=(0, 4))
        tuval = tk.Canvas(dis_cerceve, bg=t["BG_KART"], highlightthickness=0, bd=0)
        kaydirma = tk.Scrollbar(dis_cerceve, orient="vertical", command=tuval.yview, width=18)
        tuval.configure(yscrollcommand=kaydirma.set)
        kaydirma.pack(side="right", fill="y")
        tuval.pack(side="left", fill="both", expand=True)
        icerik_alani = tk.Frame(tuval, bg=t["BG_KART"], padx=24, pady=18)
        tuval_pencere = tuval.create_window((0, 0), window=icerik_alani, anchor="nw")
        def _kaydirma_guncelle(_event=None):
            tuval.configure(scrollregion=tuval.bbox("all"))
        def _genislik_guncelle(event):
            tuval.itemconfig(tuval_pencere, width=event.width)
        icerik_alani.bind("<Configure>", _kaydirma_guncelle)
        tuval.bind("<Configure>", _genislik_guncelle)
        def _fare_tekerlegi(event):
            if event.num == 4:
                tuval.yview_scroll(-2, "units")
            elif event.num == 5:
                tuval.yview_scroll(2, "units")
            elif getattr(event, "delta", 0):
                tuval.yview_scroll(int(-1 * (event.delta / 120)), "units")
        for olay in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            tuval.bind_all(olay, _fare_tekerlegi)
        def _kapat_temizle():
            for olay in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                try:
                    tuval.unbind_all(olay)
                except tk.TclError:
                    pass
            paneli_kapat()
        # Frame katmanında WM_DELETE_WINDOW gerekmez
        sekme_cerceveleri = {}
        sekme_butonlari = {}
        def sekme_sec(ad):
            for k, f in sekme_cerceveleri.items():
                f.pack_forget()
                sekme_butonlari[k].config(bg=t["BG_GIRIS"], fg=t["METIN"])
            sekme_cerceveleri[ad].pack(fill="both", expand=True)
            sekme_butonlari[ad].config(bg=t["VURGU"], fg=t["BG_ANA"])
            tuval.yview_moveto(0.0)
        for ad in ("1. Ders & Açılış/Kapanış", "2. Kullanıcı Yetkileri", "3. Duyuru, Güncelleme & Şifre"):
            btn = tk.Button(
                sekme_bar,
                text=ad,
                command=lambda a=ad: sekme_sec(a),
                font=("DejaVu Sans", 12, "bold"),
                fg=t["METIN"],
                bg=t["BG_GIRIS"],
                relief="flat",
                padx=18,
                pady=9,
                cursor="hand2",
            )
            btn.pack(side="left", padx=(0, 8))
            sekme_butonlari[ad] = btn
            sekme_cerceveleri[ad] = tk.Frame(icerik_alani, bg=t["BG_KART"])
        # --- SEKME 1: DERS & AÇILIŞ/KAPANIŞ (GENİŞ İKİ SÜTUNLU DÜZEN) ---
        s1 = sekme_cerceveleri["1. Ders & Açılış/Kapanış"]
        s1.columnconfigure(0, weight=3)
        s1.columnconfigure(1, weight=2)
        s1_sol = tk.Frame(s1, bg=t["BG_KART"])
        s1_sol.grid(row=0, column=0, sticky="nsew", padx=(0, 24))
        s1_sag = tk.Frame(s1, bg=t["BG_KART"])
        s1_sag.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        tk.Label(
            s1_sol,
            text="Ders Saatleri (Teneffüsler otomatik hesaplanır)",
            font=("DejaVu Sans", 13, "bold"),
            fg=t["VURGU"],
            bg=t["BG_KART"],
        ).pack(anchor="w", pady=(0, 8))
        bas_hdr = tk.Frame(s1_sol, bg=t["BG_KART"])
        bas_hdr.pack(fill="x", pady=(0, 4))
        for m, w_col in (("Başlangıç", 11), ("Bitiş", 11), ("Ders Adı", 24)):
            tk.Label(
                bas_hdr, text=m, width=w_col, font=("DejaVu Sans", 11, "bold"), fg=t["ALT_METIN"], bg=t["BG_KART"]
            ).pack(side="left", padx=5)
        satir_alan = tk.Frame(s1_sol, bg=t["BG_KART"])
        satir_alan.pack(fill="x")
        ders_girdileri = []
        def satir_ekle(bas="", bit="", ad=""):
            sf = tk.Frame(satir_alan, bg=t["BG_KART"])
            sf.pack(fill="x", pady=3)
            eb = tk.Entry(
                sf, width=11, font=("DejaVu Sans", 11, "bold"), bg=t["BG_GIRIS"], fg=t["METIN"],
                insertbackground=t["METIN"], relief="flat", justify="center"
            )
            ebit = tk.Entry(
                sf, width=11, font=("DejaVu Sans", 11, "bold"), bg=t["BG_GIRIS"], fg=t["METIN"],
                insertbackground=t["METIN"], relief="flat", justify="center"
            )
            ead = tk.Entry(
                sf, width=26, font=("DejaVu Sans", 11), bg=t["BG_GIRIS"], fg=t["METIN"],
                insertbackground=t["METIN"], relief="flat"
            )
            eb.insert(0, bas)
            ebit.insert(0, bit)
            ead.insert(0, ad)
            eb.pack(side="left", padx=5, ipady=4)
            ebit.pack(side="left", padx=5, ipady=4)
            ead.pack(side="left", padx=5, ipady=4)
            ders_girdileri.append((sf, eb, ebit, ead))
        for db, dbit, dad in self.ayarlar["ders_araliklari"]:
            satir_ekle(db, dbit, dad)
        sbtn = tk.Frame(s1_sol, bg=t["BG_KART"])
        sbtn.pack(anchor="w", pady=(10, 4))
        tk.Button(
            sbtn, text="+ Ders Ekle", command=lambda: satir_ekle("", "", f"{len(ders_girdileri)+1}. Ders"),
            font=("DejaVu Sans", 11, "bold"), fg=t["METIN"], bg=t["BG_GIRIS"], relief="flat", padx=14, pady=6, cursor="hand2"
        ).pack(side="left", padx=(0, 8))
        tk.Button(
            sbtn, text="- Son Satırı Sil", command=lambda: ders_girdileri.pop()[0].destroy() if len(ders_girdileri) > 1 else None,
            font=("DejaVu Sans", 11, "bold"), fg="#FCA5A5", bg=t["BG_GIRIS"], relief="flat", padx=14, pady=6, cursor="hand2"
        ).pack(side="left")
        # Sağ sütun: Açılış, Kapanış ve Genel Zaman Ayarları
        tk.Label(
            s1_sag,
            text="Açılış, Kapanış ve Zaman Ayarları",
            font=("DejaVu Sans", 13, "bold"),
            fg=t["VURGU"],
            bg=t["BG_KART"],
        ).pack(anchor="w", pady=(0, 10))
        sabah_izni_var = tk.StringVar(value=self.ayarlar.get("sabah_acilis_izni", "08:25"))
        oto_ac_aktif_var = tk.BooleanVar(value=self.ayarlar.get("otomatik_acilis_aktif", False))
        oto_ac_saat_var = tk.StringVar(value=self.ayarlar.get("otomatik_acilis_saati", "08:29"))
        kapanma_var = tk.StringVar(value=self.ayarlar.get("cikis_kapatma_saati", "17:30"))
        uyari_var = tk.StringVar(value=str(self.ayarlar.get("uyari_saniye", 20)))
        hafta_var = tk.BooleanVar(value=self.ayarlar.get("hafta_sonu_kilitli", False))
        def alan_satir(parent, etiket, var):
            f = tk.Frame(parent, bg=t["BG_KART"])
            f.pack(fill="x", pady=6)
            tk.Label(f, text=etiket, font=("DejaVu Sans", 11), fg=t["METIN"], bg=t["BG_KART"]).pack(side="left")
            tk.Entry(
                f, textvariable=var, width=10, font=("DejaVu Sans", 12, "bold"), bg=t["BG_GIRIS"],
                fg=t["METIN"], insertbackground=t["METIN"], relief="flat", justify="center"
            ).pack(side="right", ipady=5)
        alan_satir(s1_sag, "Sabah Kullanım Başlangıcı:", sabah_izni_var)
        alan_satir(s1_sag, "Otomatik Kapanma Saati:", kapanma_var)
        alan_satir(s1_sag, "Geri Sayım Uyarısı (sn):", uyari_var)
        alan_satir(s1_sag, "Otomatik Tahta Açılışı (RTC):", oto_ac_saat_var)
        tk.Frame(s1_sag, bg=t["KENAR"], height=1).pack(fill="x", pady=12)
        tk.Checkbutton(
            s1_sag,
            text="Sabah otomatik tahta açılışı aktif (BIOS RTC)",
            variable=oto_ac_aktif_var,
            font=("DejaVu Sans", 11),
            fg=t["METIN"],
            bg=t["BG_KART"],
            selectcolor=t["BG_GIRIS"],
            activebackground=t["BG_KART"],
            activeforeground=t["METIN"],
            wraplength=max(320, int(pw * 0.34)),
            justify="left",
        ).pack(anchor="w", pady=4)
        tk.Checkbutton(
            s1_sag,
            text="Hafta sonları kilit aktif olsun (Kapalıysa hafta sonu kilitsiz)",
            variable=hafta_var,
            font=("DejaVu Sans", 11),
            fg=t["METIN"],
            bg=t["BG_KART"],
            selectcolor=t["BG_GIRIS"],
            activebackground=t["BG_KART"],
            activeforeground=t["METIN"],
            wraplength=max(320, int(pw * 0.34)),
            justify="left",
        ).pack(anchor="w", pady=4)
        # --- SEKME 2: KULLANICI YETKİLERİ ---
        s2 = sekme_cerceveleri["2. Kullanıcı Yetkileri"]
        tk.Label(s2, text="Oturum ve Bakım Yetkilendirme", font=("DejaVu Sans", 14, "bold"), fg=t["VURGU"], bg=t["BG_KART"]).pack(anchor="w", pady=(0, 12))
        tk.Label(s2, text="Yetkili / Bakım Kullanıcıları (Virgülle ayırın):", font=("DejaVu Sans", 12, "bold"), fg=t["METIN"], bg=t["BG_KART"]).pack(anchor="w")
        tk.Label(s2, text="Bu oturumlar akşam, sabah erken saatte ve hafta sonu bakım için tahtayı kilitsiz ve kapanmadan kullanabilir.", font=("DejaVu Sans", 10), fg=t["ALT_METIN"], bg=t["BG_KART"], wraplength=max(700, pw - 140), justify="left").pack(anchor="w", pady=(2, 6))
        yetkili_var = tk.StringVar(value=", ".join(self.ayarlar.get("yetkili_kullanicilar", ["etapadmin", "root"])))
        tk.Entry(s2, textvariable=yetkili_var, font=("DejaVu Sans", 12), bg=t["BG_GIRIS"], fg=t["METIN"], insertbackground=t["METIN"], relief="flat").pack(fill="x", ipady=8, pady=(0, 18))
        tk.Label(s2, text="Ders Saatlerinde İzinli Kullanıcılar (Virgülle ayırın veya * yazın):", font=("DejaVu Sans", 12, "bold"), fg=t["METIN"], bg=t["BG_KART"]).pack(anchor="w")
        tk.Label(s2, text="* yazarsanız eğitim saatlerinde (08:25–17:30) tüm kullanıcı oturumları tahtayı açabilir. Sadece belirli oturumlar için kullanıcı adlarını yazın (örn: etapadmin, ogretmen, ogrenci).", font=("DejaVu Sans", 10), fg=t["ALT_METIN"], bg=t["BG_KART"], wraplength=max(700, pw - 140), justify="left").pack(anchor="w", pady=(2, 6))
        egitim_kul_var = tk.StringVar(value=", ".join(self.ayarlar.get("egitim_kullanicilari", ["*"])))
        tk.Entry(s2, textvariable=egitim_kul_var, font=("DejaVu Sans", 12), bg=t["BG_GIRIS"], fg=t["METIN"], insertbackground=t["METIN"], relief="flat").pack(fill="x", ipady=8, pady=(0, 18))
        tk.Label(s2, text=f"Şu anki aktif oturum kullanıcı adı: {self.aktif_kullanici}", font=("DejaVu Sans", 11, "bold"), fg=t["YESIL"], bg=t["BG_KART"]).pack(anchor="w", pady=(8, 0))
        # --- SEKME 3: DUYURU, GÜNCELLEME, TEMA & ŞİFRE ---
        s3 = sekme_cerceveleri["3. Duyuru, Güncelleme & Şifre"]
        mevcut_tahta_adi = (
            self._temel_ayarlar.get("sinif_adi")
            or self.ayarlar.get("sinif_adi")
            or yerel_sinif_adi_oku()
            or ""
        ).strip()
        tahta_ad_bilgi_var = tk.StringVar(
            value=(f"Mevcut Kayıtlı Tahta Adı: {mevcut_tahta_adi} (İsterseniz aşağıdan güncelleyebilirsiniz)" if mevcut_tahta_adi else "Mevcut Kayıtlı Tahta Adı: Henüz isim verilmemiş")
        )
        tk.Label(s3, text="Sınıf / Tahta Adı (Örn: 10-Bilişim, 11-A, BTA):", font=("DejaVu Sans", 12, "bold"), fg=t["YESIL"], bg=t["BG_KART"]).pack(anchor="w")
        tk.Label(s3, textvariable=tahta_ad_bilgi_var, font=("DejaVu Sans", 10, "bold"), fg=t["VURGU"], bg=t["BG_KART"]).pack(anchor="w", pady=(1, 3))
        sinif_adi_var = tk.StringVar(value=mevcut_tahta_adi)
        tk.Entry(s3, textvariable=sinif_adi_var, width=28, font=("DejaVu Sans", 12, "bold"), bg=t["BG_GIRIS"], fg=t["METIN"], insertbackground=t["METIN"], relief="flat").pack(anchor="w", ipady=6, pady=(2, 12))
        tk.Label(s3, text="Kilit Ekranı Duyurusu (Bilmecenin üzerinde görünür; bitiş saati için '[2026-12-04 14:25] Metin' yazabilirsiniz):", font=("DejaVu Sans", 11, "bold"), fg=t["ALTIN"], bg=t["BG_KART"]).pack(anchor="w")
        duyuru_var = tk.StringVar(value=self.ayarlar.get("duyuru", ""))
        tk.Entry(s3, textvariable=duyuru_var, font=("DejaVu Sans", 12), bg=t["BG_GIRIS"], fg=t["METIN"], insertbackground=t["METIN"], relief="flat").pack(fill="x", ipady=7, pady=(4, 8))
        duyuru_zaman_f = tk.Frame(s3, bg=t["BG_KART"])
        duyuru_zaman_f.pack(fill="x", pady=(0, 12))
        duyuru_bas_var = tk.StringVar(value=self.ayarlar.get("duyuru_baslangic", ""))
        duyuru_bit_var = tk.StringVar(value=self.ayarlar.get("duyuru_bitis", ""))
        tk.Label(duyuru_zaman_f, text="Başlangıç (YYYY-AA-GG SS:DD):", font=("DejaVu Sans", 10), fg=t["ALT_METIN"], bg=t["BG_KART"]).pack(side="left")
        tk.Entry(duyuru_zaman_f, textvariable=duyuru_bas_var, width=18, font=("DejaVu Sans", 10), bg=t["BG_GIRIS"], fg=t["METIN"], insertbackground=t["METIN"], relief="flat", justify="center").pack(side="left", padx=(6, 18), ipady=4)
        tk.Label(duyuru_zaman_f, text="Bitiş (YYYY-AA-GG SS:DD):", font=("DejaVu Sans", 10), fg=t["ALT_METIN"], bg=t["BG_KART"]).pack(side="left")
        tk.Entry(duyuru_zaman_f, textvariable=duyuru_bit_var, width=18, font=("DejaVu Sans", 10), bg=t["BG_GIRIS"], fg=t["METIN"], insertbackground=t["METIN"], relief="flat", justify="center").pack(side="left", padx=(6, 0), ipady=4)
        tk.Label(s3, text="Uzaktan Güncelleme Adresi (GitHub Raw Klasör URL):", font=("DejaVu Sans", 12, "bold"), fg=t["VURGU"], bg=t["BG_KART"]).pack(anchor="w")
        guncelleme_url_var = tk.StringVar(value=self.ayarlar.get("guncelleme_url", ""))
        tk.Entry(s3, textvariable=guncelleme_url_var, font=("DejaVu Sans", 11), bg=t["BG_GIRIS"], fg=t["METIN"], insertbackground=t["METIN"], relief="flat").pack(fill="x", ipady=7, pady=(4, 14))
        tk.Frame(s3, bg=t["KENAR"], height=1).pack(fill="x", pady=8)
        tk.Label(s3, text="Görünüm Teması", font=("DejaVu Sans", 13, "bold"), fg=t["VURGU"], bg=t["BG_KART"]).pack(anchor="w", pady=(4, 8))
        tema_var = tk.StringVar(value=self.ayarlar.get("tema", "Obsidyen Koyu"))
        tema_f = tk.Frame(s3, bg=t["BG_KART"])
        tema_f.pack(anchor="w", pady=(0, 14))
        for t_ad in TEMALAR.keys():
            tk.Radiobutton(
                tema_f, text=t_ad, variable=tema_var, value=t_ad, font=("DejaVu Sans", 12, "bold"),
                fg=t["METIN"], bg=t["BG_KART"], selectcolor=t["BG_GIRIS"], activebackground=t["BG_KART"], activeforeground=t["METIN"]
            ).pack(side="left", padx=(0, 20))
        tk.Frame(s3, bg=t["KENAR"], height=1).pack(fill="x", pady=8)
        tk.Label(s3, text="Yönetici Şifresini Değiştir (İsteğe Bağlı)", font=("DejaVu Sans", 13, "bold"), fg=t["VURGU"], bg=t["BG_KART"]).pack(anchor="w", pady=(4, 8))
        sifre_grid = tk.Frame(s3, bg=t["BG_KART"])
        sifre_grid.pack(anchor="w", pady=(0, 6))
        tk.Label(sifre_grid, text="Yeni Yönetici Şifresi:", font=("DejaVu Sans", 11), fg=t["METIN"], bg=t["BG_KART"]).grid(row=0, column=0, sticky="w", padx=(0, 18), pady=4)
        yeni_sifre_var = tk.StringVar()
        tk.Entry(sifre_grid, textvariable=yeni_sifre_var, show="•", width=28, font=("DejaVu Sans", 12), bg=t["BG_GIRIS"], fg=t["METIN"], insertbackground=t["METIN"], relief="flat").grid(row=1, column=0, sticky="w", padx=(0, 18), ipady=6)
        tk.Label(sifre_grid, text="Yeni Şifre (Tekrar):", font=("DejaVu Sans", 11), fg=t["METIN"], bg=t["BG_KART"]).grid(row=0, column=1, sticky="w", pady=4)
        yeni_sifre2_var = tk.StringVar()
        tk.Entry(sifre_grid, textvariable=yeni_sifre2_var, show="•", width=28, font=("DejaVu Sans", 12), bg=t["BG_GIRIS"], fg=t["METIN"], insertbackground=t["METIN"], relief="flat").grid(row=1, column=1, sticky="w", ipady=6)
        tk.Label(s3, text="Şifre değiştiğinde kilit açma, yönetici paneli, masaüstü ikonu ve program kaldırma şifresi otomatik güncellenir.", font=("DejaVu Sans", 10), fg=t["ALT_METIN"], bg=t["BG_KART"]).pack(anchor="w", pady=(6, 0))
        sekme_sec("1. Ders & Açılış/Kapanış")
        def kaydet_ve_uygula():
            nonlocal dogrulanan_sifre
            yeni_dersler = []
            for _sf, eb, ebit, ead in ders_girdileri:
                v1, v2, vad = eb.get().strip(), ebit.get().strip(), ead.get().strip()
                if not v1 and not v2:
                    continue
                try:
                    t1, t2 = parse_saat(v1), parse_saat(v2)
                except ValueError:
                    durum_lbl.config(text=f"Hatalı ders saati: '{v1} - {v2}' (HH:MM olmalı)", fg="#FCA5A5")
                    return
                if t1 >= t2:
                    durum_lbl.config(text=f"Başlangıç bitişten küçük olmalı: {v1} - {v2}", fg="#FCA5A5")
                    return
                yeni_dersler.append([v1, v2, vad or f"{len(yeni_dersler)+1}. Ders"])
            def _panel_bildirim_goster(basarili: bool, baslik_m: str, detay_m: str):
                durum_lbl.config(text=("✅ " if basarili else "❌ ") + detay_m, fg=(self.tema["YESIL"] if basarili else "#FCA5A5"))
                b_katman = tk.Frame(win, bg=t["BG_KART"], highlightbackground=(self.tema["YESIL"] if basarili else t["KIRMIZI"]), highlightthickness=3, padx=28, pady=22)
                b_katman.place(relx=0.5, rely=0.5, anchor="center")
                b_katman.lift()
                tk.Label(b_katman, text=("✅  " + baslik_m if basarili else "❌  " + baslik_m), font=("DejaVu Sans", 15, "bold"), fg=(self.tema["YESIL"] if basarili else "#FCA5A5"), bg=t["BG_KART"]).pack(pady=(0, 8))
                tk.Label(b_katman, text=detay_m, font=("DejaVu Sans", 11, "bold"), fg=t["METIN"], bg=t["BG_KART"], wraplength=520, justify="center").pack(pady=(0, 14))
                tk.Button(b_katman, text="Tamam", command=b_katman.destroy, font=("DejaVu Sans", 12, "bold"), fg="#05070D", bg=(self.tema["YESIL"] if basarili else t["ALTIN"]), relief="flat", padx=24, pady=6, cursor="hand2").pack()

            if not yeni_dersler:
                _panel_bildirim_goster(False, "KAYIT BAŞARISIZ", "En az 1 geçerli ders saati tanımlanmalıdır.")
                return
            yeni_dersler.sort(key=lambda x: parse_saat(x[0]))
            for ad_alan, deger_str in (
                ("Sabah kullanım başlangıcı", sabah_izni_var.get().strip()),
                ("Otomatik açılış saati", oto_ac_saat_var.get().strip()),
                ("Otomatik kapanma saati", kapanma_var.get().strip()),
            ):
                if deger_str:
                    try:
                        parse_saat(deger_str)
                    except ValueError:
                        _panel_bildirim_goster(False, "KAYIT BAŞARISIZ", f"{ad_alan} HH:MM biçiminde olmalıdır.")
                        return
            try:
                uy_sn = int(uyari_var.get().strip())
                if not (5 <= uy_sn <= 120):
                    raise ValueError()
            except ValueError:
                _panel_bildirim_goster(False, "KAYIT BAŞARISIZ", "Geri sayım uyarısı 5–120 saniye arasında olmalıdır.")
                return
            yeni_hash = self.ayarlar["yonetici_sifre_hash"]
            p1, p2 = yeni_sifre_var.get().strip(), yeni_sifre2_var.get().strip()
            if p1 or p2:
                if len(p1) < 4:
                    _panel_bildirim_goster(False, "KAYIT BAŞARISIZ", "Yeni şifre en az 4 karakter olmalıdır.")
                    return
                if p1 != p2:
                    _panel_bildirim_goster(False, "KAYIT BAŞARISIZ", "Girilen yeni şifreler uyuşmuyor!")
                    return
                yeni_hash = sifre_ozetle(p1)
            yeni_sinif_ad = sinif_adi_var.get().strip()
            yeni_ayar = {
                "yonetici_sifre_hash": yeni_hash,
                "etap_yetkili_sifre_hash": self.ayarlar.get("etap_yetkili_sifre_hash", VARSAYILAN_ETAP_YETKILI_HASH),
                "mesai_disi_sure_sn": self.ayarlar.get("mesai_disi_sure_sn", 60),
                "mesai_disi_max_hak": self.ayarlar.get("mesai_disi_max_hak", 3),
                "sabah_acilis_izni": sabah_izni_var.get().strip() or "08:25",
                "otomatik_acilis_aktif": bool(oto_ac_aktif_var.get()),
                "otomatik_acilis_saati": oto_ac_saat_var.get().strip() or "08:29",
                "cikis_kapatma_saati": kapanma_var.get().strip(),
                "uyari_saniye": uy_sn,
                "hafta_sonu_kilitli": bool(hafta_var.get()),
                "yetkili_kullanicilar": kullanici_listesi_temizle(yetkili_var.get()) or ["etapadmin", "root"],
                "egitim_kullanicilari": kullanici_listesi_temizle(egitim_kul_var.get()) or ["*"],
                "tema": tema_var.get(),
                "sinif_adi": yeni_sinif_ad,
                "duyuru": duyuru_var.get().strip(),
                "duyuru_baslangic": duyuru_bas_var.get().strip(),
                "duyuru_bitis": duyuru_bit_var.get().strip(),
                "guncelleme_url": guncelleme_url_var.get().strip().rstrip("/"),
                "form_url": self._temel_ayarlar.get("form_url", VARSAYILAN_AYARLAR["form_url"]),
                "ders_araliklari": yeni_dersler,
            }
            yerel_sinif_adi_kaydet(yeni_sinif_ad)
            ok, msj = ayarlari_kaydet(yeni_ayar, dogrulanan_sifre)
            if ok:
                if p1:
                    dogrulanan_sifre = p1
                self._temel_ayarlar = dict(yeni_ayar)
                self.ayarlar = sinif_kurallari_uygula(merkez_ayarlari_uygula(self._temel_ayarlar, self._merkez_uzak_veri), self._sinif_uzak_veri)
                self.temayi_uygula(self.ayarlar["tema"])
                self._duyuru_gorunumunu_guncelle()
                self._sinif_buton_durumu_guncelle(datetime.now())
                self._form_bildirim_kontrol_baslat(zorla=True)
                yeni_sifre_var.set("")
                yeni_sifre2_var.set("")
                tahta_ad_bilgi_var.set(
                    f"Mevcut Kayıtlı Tahta Adı: {yeni_sinif_ad} (Güncellendi)" if yeni_sinif_ad else "Mevcut Kayıtlı Tahta Adı: Henüz isim verilmemiş"
                )
                ozet_ok = msj + (f"\nTahta Adı: {yeni_sinif_ad}" if yeni_sinif_ad else "")
                _panel_bildirim_goster(True, "KAYIT BAŞARILI", ozet_ok)
            else:
                _panel_bildirim_goster(False, "KAYIT BAŞARISIZ", f"Kayıt yapılamadı.\nNeden: {msj}")
        tk.Button(
            btn_satir, text="Kaydet ve Uygula", command=kaydet_ve_uygula,
            font=("DejaVu Sans", 13, "bold"), fg="#05070D", bg=t["VURGU"],
            relief="flat", padx=28, pady=10, cursor="hand2"
        ).pack(side="left", padx=10)
        tk.Button(
            btn_satir, text="Kapat", command=_kapat_temizle,
            font=("DejaVu Sans", 13, "bold"), fg=t["METIN"], bg=t["BG_GIRIS"],
            relief="flat", padx=28, pady=10, cursor="hand2"
        ).pack(side="left", padx=10)
    # ==========================================================================
    # KİLİT, BİLMECE, SES, KLAVYE VE ZAMAN YÖNETİMİ
    # ==========================================================================
    def _ilk_kurulum_tahta_adi_kontrol(self):
        """İlk çalışmada tahtaya henüz isim verilmemişse tek seferlik tahta adı giriş ekranını açar."""
        mevcut_ad = (
            self._temel_ayarlar.get("sinif_adi")
            or self.ayarlar.get("sinif_adi")
            or yerel_sinif_adi_oku()
            or ""
        ).strip()
        if mevcut_ad:
            return
        if self.ilk_kurulum_pencere is not None and self.ilk_kurulum_pencere.winfo_exists():
            self.ilk_kurulum_pencere.lift()
            return

        t = self.tema
        dlg = tk.Toplevel(self.root)
        dlg.title("İlk Kurulum — Tahta Adı Tanımlama")
        dlg.configure(bg=t["BG_ANA"])
        dlg.resizable(False, False)
        dlg.attributes("-topmost", True)
        self.ilk_kurulum_pencere = dlg

        if self.kilitli:
            try:
                self.root.grab_release()
            except tk.TclError:
                pass

        def kapat():
            try:
                dlg.destroy()
            except tk.TclError:
                pass
            self.ilk_kurulum_pencere = None
            if self.kilitli:
                self._en_uste_zorla()
                self._global_yakala()

        kart = tk.Frame(
            dlg,
            bg=t["BG_KART"],
            highlightbackground=t["VURGU"],
            highlightthickness=2,
            padx=30,
            pady=22,
        )
        kart.pack(padx=16, pady=16, fill="both", expand=True)

        tk.Label(
            kart,
            text="İLK KURULUM — TAHTA ADI",
            font=("DejaVu Sans", self._fs(16), "bold"),
            fg=t["VURGU"],
            bg=t["BG_KART"],
        ).pack(pady=(0, 6))
        tk.Label(
            kart,
            text="Bu ekran sadece ilk çalışmada bir kez çıkar.\nLütfen bu tahtanın sınıf / atölye adını girin (Örn: 10-Bilişim, 11-A, BTA):",
            font=("DejaVu Sans", self._fs(11)),
            fg=t["ALT_METIN"],
            bg=t["BG_KART"],
            justify="center",
        ).pack(pady=(0, 12))

        ad_var = tk.StringVar()
        giris = tk.Entry(
            kart,
            textvariable=ad_var,
            font=("DejaVu Sans", self._fs(18), "bold"),
            fg=t["METIN"],
            bg=t["BG_GIRIS"],
            insertbackground=t["METIN"],
            relief="flat",
            width=22,
            justify="center",
        )
        giris.pack(ipady=8, pady=(0, 8))

        durum_lbl = tk.Label(
            kart,
            text="",
            font=("DejaVu Sans", self._fs(11), "bold"),
            fg="#FCA5A5",
            bg=t["BG_KART"],
            wraplength=500,
            justify="center",
        )
        durum_lbl.pack(pady=(0, 10))

        def kaydet(_event=None):
            girilen = ad_var.get().strip()
            if len(girilen) < 2:
                durum_lbl.config(text="Lütfen geçerli bir tahta/sınıf adı girin (en az 2 karakter).", fg="#FCA5A5")
                giris.focus_force()
                return
            yerel_ok = yerel_sinif_adi_kaydet(girilen)
            self._temel_ayarlar["sinif_adi"] = girilen
            ayar_ok, ayar_msj = ayarlari_kaydet(self._temel_ayarlar, "")
            self.ayarlar = sinif_kurallari_uygula(
                merkez_ayarlari_uygula(self._temel_ayarlar, self._merkez_uzak_veri),
                self._sinif_uzak_veri,
            )
            self._sinif_buton_durumu_guncelle(datetime.now())
            self._sinif_ota_kontrol_baslat(zorla=True)
            self._form_bildirim_kontrol_baslat(zorla=True)
            ozet_hb = f"M:{self._son_raporlanan_mesaj_hash or '-'}|B:{self._son_raporlanan_belge_hash or '-'}|U:{self._son_raporlanan_url_hash or '-'}"
            telemetri_olay_gonder(self.ayarlar, "HEARTBEAT", "İlk Kurulum", ozet_hb, f"Tahta Adı: {girilen}", self.kilitli)

            if ayar_ok or yerel_ok:
                durum_lbl.config(text=f"✅ Kayıt başarılı! Tahta adı '{girilen}' olarak kaydedildi.", fg=t["YESIL"])
                dlg.after(900, kapat)
            else:
                durum_lbl.config(text=f"❌ Kayıt başarısız! Neden: {ayar_msj}", fg="#FCA5A5")

        btn_f = tk.Frame(kart, bg=t["BG_KART"])
        btn_f.pack(pady=(0, 10))
        tk.Button(
            btn_f,
            text="✔ Kaydet ve Başlat",
            command=kaydet,
            font=("DejaVu Sans", self._fs(12), "bold"),
            fg="#05070D",
            bg=t["YESIL"],
            activebackground="#4ADE80",
            relief="flat",
            padx=24,
            pady=8,
            cursor="hand2",
        ).pack(side="left", padx=(0, 8))
        tk.Button(
            btn_f,
            text="Sonra Gir",
            command=kapat,
            font=("DejaVu Sans", self._fs(11)),
            fg=t["METIN"],
            bg=t["BG_GIRIS"],
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2",
        ).pack(side="left")

        # Dokunmatik tahta için dahili klavye
        klv_f = tk.Frame(kart, bg=t["BG_KART"])
        klv_f.pack(pady=(2, 0))
        buyuk_harf = {"val": True}
        harf_butonlari = []
        shift_btn_ref = {"btn": None}

        def _tr_buyuk(ch: str) -> str:
            ozel = {"i": "İ", "ı": "I", "ğ": "Ğ", "ü": "Ü", "ş": "Ş", "ö": "Ö", "ç": "Ç"}
            return ozel.get(ch, ch.upper())

        def _shift_degistir():
            buyuk_harf["val"] = not buyuk_harf["val"]
            for bw, ch0 in harf_butonlari:
                bw.config(text=(_tr_buyuk(ch0) if buyuk_harf["val"] else ch0))
            if shift_btn_ref["btn"] is not None:
                shift_btn_ref["btn"].config(
                    bg=(t["VURGU"] if buyuk_harf["val"] else t["BG_GIRIS"]),
                    fg=("#05070D" if buyuk_harf["val"] else t["METIN"]),
                )

        for satir in (
            ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "Boşluk"],
            ["q", "w", "e", "r", "t", "y", "u", "ı", "o", "p", "ğ", "ü"],
            ["a", "s", "d", "f", "g", "h", "j", "k", "l", "ş", "i"],
            ["⇧", "z", "x", "c", "v", "b", "n", "m", "ö", "ç", "⌫", "Sil"],
        ):
            sf = tk.Frame(klv_f, bg=t["BG_KART"])
            sf.pack(pady=2)
            for tus in satir:
                if tus == "⇧":
                    sb = tk.Button(
                        sf, text="⇧", command=_shift_degistir,
                        font=("DejaVu Sans", 11, "bold"),
                        fg="#05070D", bg=t["VURGU"],
                        relief="flat", width=4, pady=4, cursor="hand2",
                    )
                    sb.pack(side="left", padx=2)
                    shift_btn_ref["btn"] = sb
                    continue

                def _bas(ch=tus):
                    if ch == "⌫":
                        ad_var.set(ad_var.get()[:-1])
                    elif ch == "Sil":
                        ad_var.set("")
                    elif ch == "Boşluk":
                        ad_var.set(ad_var.get() + " ")
                        giris.icursor(tk.END)
                    else:
                        yaz = _tr_buyuk(ch) if (buyuk_harf["val"] and ch.isalpha()) else ch
                        ad_var.set(ad_var.get() + yaz)
                        giris.icursor(tk.END)
                    giris.focus_force()

                gorunen = _tr_buyuk(tus) if (buyuk_harf["val"] and tus.isalpha() and len(tus) == 1) else tus
                gen = 6 if tus == "Boşluk" else (5 if tus in ("⌫", "Sil") else 3)
                b = tk.Button(
                    sf, text=gorunen, command=_bas,
                    font=("DejaVu Sans", 11, "bold"),
                    fg=t["METIN"], bg=t["BG_GIRIS"],
                    activebackground=t["VURGU"], activeforeground="#05070D",
                    relief="flat", width=gen, pady=4, cursor="hand2",
                )
                b.pack(side="left", padx=2)
                if tus.isalpha() and len(tus) == 1:
                    harf_butonlari.append((b, tus))

        giris.bind("<Return>", kaydet)
        giris.bind("<KP_Enter>", kaydet)
        dlg.protocol("WM_DELETE_WINDOW", kapat)
        dlg.update_idletasks()
        w = dlg.winfo_reqwidth()
        h = dlg.winfo_reqheight()
        x = max(12, (self.ekran_w - w) // 2)
        y = max(12, (self.ekran_h - h) // 2)
        dlg.geometry(f"{w}x{h}+{x}+{y}")
        dlg.lift()
        dlg.focus_force()
        giris.focus_force()

    def _sinif_buton_durumu_guncelle(self, simdi_dt: datetime):
        if sinif_giris_penceresi_aktif_mi(simdi_dt, self._temel_ayarlar):
            if not self.sinif_tanimla_btn.winfo_ismapped():
                self.sinif_tanimla_btn.pack(pady=(6, 4), before=self.hata_etiket)
        else:
            if self.sinif_tanimla_btn.winfo_ismapped():
                self.sinif_tanimla_btn.pack_forget()
    def sinif_adi_tanimla_ac(self):
        simdi = datetime.now()
        if not sinif_giris_penceresi_aktif_mi(simdi, self._temel_ayarlar):
            self._sinif_buton_durumu_guncelle(simdi)
            return
        if self.sinif_giris_pencere is not None and self.sinif_giris_pencere.winfo_exists():
            self.sinif_giris_pencere.lift()
            return
        t = self.tema
        # Ana kilit penceresinin üzerinde tam ekran ayrı bir katman (X11 odak ve dokunmatik sorunsuz)
        katman = tk.Frame(self.root, bg=t["BG_ANA"])
        katman.place(relx=0, rely=0, relwidth=1, relheight=1)
        katman.lift()
        self.sinif_giris_pencere = katman
        def kapat():
            try:
                katman.destroy()
            except tk.TclError:
                pass
            self.sinif_giris_pencere = None
            if self.kilitli:
                self._en_uste_zorla()
                self._global_yakala()
        kart = tk.Frame(
            katman,
            bg=t["BG_KART"],
            highlightbackground=t["ALTIN"],
            highlightthickness=2,
            padx=36,
            pady=28,
        )
        kart.place(relx=0.5, rely=0.5, anchor="center")
        baslik_lbl = tk.Label(
            kart,
            text="SINIF ADI TANIMLAMA",
            font=("DejaVu Sans", 18, "bold"),
            fg=t["ALTIN"],
            bg=t["BG_KART"],
        )
        baslik_lbl.pack(pady=(0, 6))
        aciklama_lbl = tk.Label(
            kart,
            text="Devam etmek için sınıf tanımlama şifresini girin.",
            font=("DejaVu Sans", 12),
            fg=t["ALT_METIN"],
            bg=t["BG_KART"],
        )
        aciklama_lbl.pack(pady=(0, 14))
        # AŞAMA 1: ŞİFRE ALANI
        sifre_alani = tk.Frame(kart, bg=t["BG_KART"])
        sifre_alani.pack(fill="x")
        tk.Label(
            sifre_alani,
            text="Şifre:",
            font=("DejaVu Sans", 12, "bold"),
            fg=t["METIN"],
            bg=t["BG_KART"],
        ).pack(anchor="w")
        sifre_v = tk.StringVar()
        sifre_e = tk.Entry(
            sifre_alani,
            textvariable=sifre_v,
            show="•",
            font=("DejaVu Sans", 17),
            bg=t["BG_GIRIS"],
            fg=t["METIN"],
            insertbackground=t["METIN"],
            relief="flat",
            width=22,
            justify="center",
        )
        sifre_e.pack(ipady=8, pady=(4, 12))
        # AŞAMA 2: SINIF ADI ALANI (şifre doğrulanınca açılır)
        sinif_alani = tk.Frame(kart, bg=t["BG_KART"])
        tk.Label(
            sinif_alani,
            text="Sınıf / Atölye Adı (Örn: 10A, 11-B, Bta2):",
            font=("DejaVu Sans", 12, "bold"),
            fg=t["YESIL"],
            bg=t["BG_KART"],
        ).pack(anchor="w")
        sinif_v = tk.StringVar()
        sinif_e = tk.Entry(
            sinif_alani,
            textvariable=sinif_v,
            font=("DejaVu Sans", 18, "bold"),
            bg=t["BG_GIRIS"],
            fg=t["METIN"],
            insertbackground=t["METIN"],
            relief="flat",
            width=22,
            justify="center",
        )
        sinif_e.pack(ipady=8, pady=(4, 12))
        # AŞAMA 3: ONAY ALANI (kayıt öncesi son kontrol)
        onay_alani = tk.Frame(kart, bg=t["BG_KART"])
        onay_mesaj_lbl = tk.Label(
            onay_alani,
            text="",
            font=("DejaVu Sans", 15, "bold"),
            fg=t["METIN"],
            bg=t["BG_KART"],
            justify="center",
        )
        onay_mesaj_lbl.pack(pady=(6, 16))
        onay_btn_f = tk.Frame(onay_alani, bg=t["BG_KART"])
        onay_btn_f.pack()
        durum_l = tk.Label(kart, text="", font=("DejaVu Sans", 11, "bold"), fg="#FCA5A5", bg=t["BG_KART"])
        durum_l.pack(pady=(0, 10))
        aktif_alan = {"entry": sifre_e, "var": sifre_v}
        dogrulandi = {"ok": False}
        buyuk_harf = {"val": False}
        bekleyen_sinif = {"val": ""}
        def _tr_buyuk(ch: str) -> str:
            ozel = {"i": "İ", "ı": "I", "ğ": "Ğ", "ü": "Ü", "ş": "Ş", "ö": "Ö", "ç": "Ç"}
            return ozel.get(ch, ch.upper())
        def _sifre_normalize(metin: str) -> str:
            return metin.strip().replace("İ", "i").replace("I", "i").replace("ı", "i").lower()
        def sifre_dogrula(_event=None):
            temiz = _sifre_normalize(sifre_v.get())
            if sifre_ozetle(temiz) == SINIF_GIRIS_SIFRE_HASH:
                dogrulandi["ok"] = True
                sifre_alani.pack_forget()
                dogrula_btn.pack_forget()
                aciklama_lbl.config(text="Sınıf adını yazıp Onayla butonuna basın (Büyük/küçük harf için ⇧ kullanabilirsiniz).")
                sinif_alani.pack(fill="x", before=durum_l)
                kaydet_btn.pack(side="left", padx=(0, 10), before=iptal_btn)
                durum_l.config(text="", fg=t["YESIL"])
                aktif_alan["entry"] = sinif_e
                aktif_alan["var"] = sinif_v
                sinif_e.focus_force()
            else:
                sifre_v.set("")
                durum_l.config(text="Hatalı şifre! Lütfen tekrar deneyin.", fg="#FCA5A5")
                sifre_e.focus_force()
        def sinif_onay_sor(_event=None):
            if not dogrulandi["ok"]:
                return
            girilen_sinif = sinif_v.get().strip()
            if len(girilen_sinif) < 2:
                durum_l.config(text="Lütfen geçerli bir sınıf adı girin (örn: 10A, BTA2).", fg="#FCA5A5")
                sinif_e.focus_force()
            bekleyen_sinif["val"] = girilen_sinif
            durum_l.config(text="")
            sinif_alani.pack_forget()
            btn_f.pack_forget()
            klv_f.pack_forget()
            aciklama_lbl.config(text="Kaydetmeden önce sınıf adını son kez kontrol edin.")
            onay_mesaj_lbl.config(text=f"Sınıf adı  “{girilen_sinif}”  olacak.\nOnay veriyor musunuz?")
            onay_alani.pack(fill="x", before=durum_l)
        def sinif_kesin_kaydet():
            girilen_sinif = bekleyen_sinif["val"]
            if not girilen_sinif:
                return
            yerel_sinif_adi_kaydet(girilen_sinif)
            self._temel_ayarlar["sinif_adi"] = girilen_sinif
            self.ayarlar = sinif_kurallari_uygula(merkez_ayarlari_uygula(self._temel_ayarlar, self._merkez_uzak_veri), self._sinif_uzak_veri)
            self._sinif_buton_durumu_guncelle(datetime.now())
            self._sinif_ota_kontrol_baslat(zorla=True)
            self._form_bildirim_kontrol_baslat(zorla=True)
            kapat()
        def sinif_duzeltmeye_don():
            onay_alani.pack_forget()
            aciklama_lbl.config(text="Sınıf adını düzeltip tekrar Onayla butonuna basın.")
            sinif_alani.pack(fill="x", before=durum_l)
            btn_f.pack(pady=(0, 12))
            klv_f.pack(pady=(4, 0))
            sinif_e.focus_force()
        tk.Button(
            onay_btn_f,
            text="Evet, Kaydet",
            command=sinif_kesin_kaydet,
            font=("DejaVu Sans", 13, "bold"),
            fg="#05070D",
            bg=t["YESIL"],
            relief="flat",
            padx=24,
            pady=10,
            cursor="hand2",
        ).pack(side="left", padx=10)
        tk.Button(
            onay_btn_f,
            text="Hayır, Düzelt",
            command=sinif_duzeltmeye_don,
            font=("DejaVu Sans", 13, "bold"),
            fg="#05070D",
            bg=t["ALTIN"],
            relief="flat",
            padx=24,
            pady=10,
            cursor="hand2",
        ).pack(side="left", padx=10)
        btn_f = tk.Frame(kart, bg=t["BG_KART"])
        btn_f.pack(pady=(0, 12))
        dogrula_btn = tk.Button(
            btn_f,
            text="Şifreyi Onayla",
            command=sifre_dogrula,
            font=("DejaVu Sans", 12, "bold"),
            fg="#05070D",
            bg=t["VURGU"],
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
        )
        dogrula_btn.pack(side="left", padx=(0, 10))
        kaydet_btn = tk.Button(
            btn_f,
            text="Onayla ve Kaydet",
            command=sinif_onay_sor,
            font=("DejaVu Sans", 12, "bold"),
            fg="#05070D",
            bg=t["YESIL"],
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
        )
        iptal_btn = tk.Button(
            btn_f,
            text="İptal",
            command=kapat,
            font=("DejaVu Sans", 12, "bold"),
            fg=t["METIN"],
            bg=t["BG_GIRIS"],
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
        )
        iptal_btn.pack(side="left")
        # Dokunmatik ekran klavyesi (Büyük/Küçük harf destekli)
        klv_f = tk.Frame(kart, bg=t["BG_KART"])
        klv_f.pack(pady=(4, 0))
        harf_butonlari = []
        shift_btn_ref = {"btn": None}
        def _shift_degistir():
            buyuk_harf["val"] = not buyuk_harf["val"]
            for btn_w, temel_ch in harf_butonlari:
                btn_w.config(text=(_tr_buyuk(temel_ch) if buyuk_harf["val"] else temel_ch))
            if shift_btn_ref["btn"] is not None:
                shift_btn_ref["btn"].config(
                    bg=(t["VURGU"] if buyuk_harf["val"] else t["BG_GIRIS"]),
                    fg=("#05070D" if buyuk_harf["val"] else t["METIN"]),
                )
        for satir in (
            ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "Boşluk"],
            ["q", "w", "e", "r", "t", "y", "u", "ı", "o", "p", "ğ", "ü"],
            ["a", "s", "d", "f", "g", "h", "j", "k", "l", "ş", "i"],
            ["⇧", "z", "x", "c", "v", "b", "n", "m", "ö", "ç", "⌫", "Sil"],
        ):
            sf = tk.Frame(klv_f, bg=t["BG_KART"])
            sf.pack(pady=2)
            for tus in satir:
                if tus == "⇧":
                    sb = tk.Button(
                        sf,
                        text="⇧",
                        command=_shift_degistir,
                        font=("DejaVu Sans", 11, "bold"),
                        fg=t["METIN"],
                        bg=t["BG_GIRIS"],
                        activebackground=t["VURGU"],
                        activeforeground="#05070D",
                        relief="flat",
                        width=4,
                        pady=5,
                        cursor="hand2",
                    )
                    sb.pack(side="left", padx=2)
                    shift_btn_ref["btn"] = sb
                    continue
                def _bas(ch=tus):
                    v = aktif_alan["var"]
                    e = aktif_alan["entry"]
                    if ch == "⌫":
                        v.set(v.get()[:-1])
                    elif ch == "Sil":
                        v.set("")
                    elif ch == "Boşluk":
                        v.set(v.get() + " ")
                        e.icursor(tk.END)
                    else:
                        yazilacak = _tr_buyuk(ch) if (buyuk_harf["val"] and ch.isalpha()) else ch
                        v.set(v.get() + yazilacak)
                        e.icursor(tk.END)
                    e.focus_force()
                genislik = 6 if tus == "Boşluk" else (5 if tus in ("⌫", "Sil") else 3)
                b = tk.Button(
                    sf,
                    text=tus,
                    command=_bas,
                    font=("DejaVu Sans", 11, "bold"),
                    fg=t["METIN"],
                    bg=t["BG_GIRIS"],
                    activebackground=t["VURGU"],
                    activeforeground="#05070D",
                    relief="flat",
                    width=genislik,
                    pady=5,
                    cursor="hand2",
                )
                b.pack(side="left", padx=2)
                if tus.isalpha() and len(tus) == 1:
                    harf_butonlari.append((b, tus))
        sifre_e.bind("<Return>", sifre_dogrula)
        sifre_e.bind("<KP_Enter>", sifre_dogrula)
        sinif_e.bind("<Return>", sinif_onay_sor)
        sinif_e.bind("<KP_Enter>", sinif_onay_sor)
        sifre_e.focus_force()
    def _sinif_ota_kontrol_baslat(self, zorla: bool = False):
        if self._sinif_ota_calisiyor:
            return
        simdi_ts = _time.monotonic()
        if not zorla and (simdi_ts - self._son_sinif_ota_ts < 60.0):
            return
        base_url = (self._temel_ayarlar.get("guncelleme_url") or "").strip().rstrip("/")
        if not base_url.startswith("http"):
            return
        self._son_sinif_ota_ts = simdi_ts
        self._sinif_ota_calisiyor = True
        def _is():
            try:
                ctx = _meb_ssl_context(True)
                guncellendi = False
                try:
                    req_m = urllib.request.Request(
                        f"{base_url}/ayarlar_merkez.json",
                        headers={"User-Agent": f"AyseEgeTahtaOTA/{SURUM}", "Cache-Control": "no-cache"},
                    )
                    with _meb_urlopen(req_m, timeout=6) as resp_m:
                        veri_m = json.loads(resp_m.read().decode("utf-8"))
                    if isinstance(veri_m, dict) and uzak_veri_imza_dogrula(veri_m):
                        self._merkez_uzak_veri = veri_m
                        guncellendi = True
                except Exception:
                    pass
                try:
                    req_s = urllib.request.Request(
                        f"{base_url}/sinif_ayarlari.json",
                        headers={"User-Agent": f"AyseEgeTahtaOTA/{SURUM}", "Cache-Control": "no-cache"},
                    )
                    with _meb_urlopen(req_s, timeout=6) as resp_s:
                        veri_s = json.loads(resp_s.read().decode("utf-8"))
                    if isinstance(veri_s, dict) and uzak_veri_imza_dogrula(veri_s):
                        self._sinif_uzak_veri = veri_s
                        guncellendi = True
                except Exception:
                    pass
                if guncellendi:
                    self.root.after(0, self._sinif_kurallarini_yenile)
            finally:
                self._sinif_ota_calisiyor = False
        threading.Thread(target=_is, daemon=True).start()
    def _baglanti_bildirim_karti_olustur(self):
        t = self.tema
        w, h = 630, 224
        x = max(12, self.ekran_w - w - 24)
        y = max(12, self.ekran_h - h - 50)
        pencere = tk.Toplevel(self.root)
        pencere.overrideredirect(True)
        pencere.attributes("-topmost", True)
        pencere.protocol("WM_DELETE_WINDOW", self._baglanti_kart_kapat_tiklandi)
        pencere.configure(bg=t["BG_KART"])
        pencere.geometry(f"{w}x{h}+{x}+{y}")

        cerceve = tk.Frame(
            pencere, bg=t["BG_KART"], highlightbackground=t["VURGU"], highlightthickness=3, padx=20, pady=16
        )
        cerceve.pack(fill="both", expand=True)

        # Üst kısım: Açıklama metni (belirgin ve büyük) + sağ üstte kapatma butonu
        ust_row = tk.Frame(cerceve, bg=t["BG_KART"])
        ust_row.pack(fill="x", pady=(0, 10))
        aciklama_lbl = tk.Label(
            ust_row,
            text="🔗 Web Bağlantısı",
            font=("DejaVu Sans", 16, "bold"),
            fg="#FFFFFF",
            bg=t["BG_KART"],
            anchor="nw",
            justify="left",
            wraplength=525,
        )
        aciklama_lbl.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Button(
            ust_row,
            text="✕",
            command=self._baglanti_kart_kapat_tiklandi,
            font=("DejaVu Sans", 13, "bold"),
            fg="#FFFFFF",
            bg="#DC2626",
            activebackground="#EF4444",
            relief="flat",
            padx=11,
            pady=3,
            cursor="hand2",
        ).pack(side="right", anchor="ne")

        # Ayırıcı vurgu çizgisi
        ayirici = tk.Frame(cerceve, bg=t["VURGU"], height=2)
        ayirici.pack(fill="x", pady=(0, 12))

        # Alt kısım: Tıklanabilir belirgin link
        url_lbl = tk.Label(
            cerceve,
            text="",
            font=("DejaVu Sans", 14, "bold", "underline"),
            fg="#7DD3FC",
            bg=t["BG_KART"],
            anchor="w",
            justify="left",
            wraplength=585,
            cursor="hand2",
        )
        url_lbl.pack(fill="x", pady=(0, 6))
        url_lbl.bind("<Button-1>", lambda _e: self._baglanti_tarayicida_ac())

        ipucu_lbl = tk.Label(
            cerceve,
            text="Tarayıcıda açmak için yukarıdaki bağlantıya tıklayın",
            font=("DejaVu Sans", 11, "bold"),
            fg="#94A3B8",
            bg=t["BG_KART"],
            anchor="w",
            cursor="hand2",
        )
        ipucu_lbl.pack(fill="x")
        ipucu_lbl.bind("<Button-1>", lambda _e: self._baglanti_tarayicida_ac())

        pencere.withdraw()
        self.baglanti_pencere = pencere
        self.baglanti_cerceve = cerceve
        self.baglanti_ust_row = ust_row
        self.baglanti_ayirici = ayirici
        self.baglanti_baslik_lbl = aciklama_lbl
        self.baglanti_aciklama_lbl = aciklama_lbl
        self.baglanti_url_lbl = url_lbl
        self.baglanti_ipucu_lbl = ipucu_lbl

    def _baglanti_tarayicida_ac(self):
        hedef_url = (self._aktif_baglanti_url or "").strip()
        if not hedef_url.startswith("http"):
            return
        if os.name == "nt":
            try:
                os.startfile(hedef_url)
            except OSError:
                pass
        else:
            for tarayici in ("xdg-open", "chromium", "chromium-browser", "google-chrome", "firefox"):
                if shutil.which(tarayici):
                    try:
                        subprocess.Popen([tarayici, hedef_url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                        break
                    except OSError:
                        continue
        u_hash_t = hashlib.sha256((self._aktif_baglanti_anahtar or hedef_url).encode("utf-8")).hexdigest()[:12]
        telemetri_olay_gonder(self.ayarlar, "URL", "Tarayıcıda Açıldı", u_hash_t, hedef_url[:80], self.kilitli)
        self._kapatilan_baglanti_anahtar = self._aktif_baglanti_anahtar
        self._baglanti_kart_gizle()

    def _baglanti_kart_kapat_tiklandi(self):
        if self._aktif_baglanti_anahtar:
            self._kapatilan_baglanti_anahtar = self._aktif_baglanti_anahtar
        self._baglanti_kart_gizle()

    def _baglanti_kart_gizle(self):
        if self.baglanti_pencere is None:
            return
        try:
            self.baglanti_pencere.withdraw()
        except tk.TclError:
            pass

    def _baglanti_ve_youtube_kontrol_et(self):
        if self.baglanti_pencere is None:
            return
        simdi_dt = datetime.now()
        goster_uygun, _beklemede = ortama_ve_zamana_uygun_mu(
            simdi_dt,
            self.ayarlar,
            self.ayarlar.get("medya_modu") or self.ayarlar.get("yayin_ortami") or "derste",
            self.ayarlar.get("medya_baslangic") or self.ayarlar.get("yayin_baslangic") or "",
            self.ayarlar.get("medya_bitis") or self.ayarlar.get("yayin_bitis") or "",
            self.ayarlar.get("medya_bitis_modu") or self.ayarlar.get("yayin_bitis_modu") or "tarih_saat",
        )
        yt_url = (self.ayarlar.get("youtube_url") or "").strip()
        ln_url = (self.ayarlar.get("link_url") or "").strip()
        aciklama = (self.ayarlar.get("link_aciklama") or "").strip()
        hedef_url = ln_url if ln_url.startswith("http") else (yt_url if yt_url.startswith("http") else "")
        low_u = hedef_url.lower()
        youtube_mi = bool(hedef_url) and ("youtube.com" in low_u or "youtu.be" in low_u or yt_url.startswith("http"))

        if not goster_uygun or not hedef_url:
            self._aktif_baglanti_url = ""
            self._aktif_baglanti_anahtar = ""
            if not hedef_url:
                self._kapatilan_baglanti_anahtar = ""
            self._baglanti_kart_gizle()
            return

        anahtar = f"{hedef_url}|{aciklama}"
        if anahtar != self._aktif_baglanti_anahtar:
            self._aktif_baglanti_url = hedef_url
            self._aktif_baglanti_anahtar = anahtar
            if self._kapatilan_baglanti_anahtar != anahtar:
                self._kapatilan_baglanti_anahtar = ""

        if self.kilitli or self._kapatilan_baglanti_anahtar == anahtar:
            self._baglanti_kart_gizle()
            return

        try:
            t = self.tema
            renk = "#F59E0B" if youtube_mi else "#38BDF8"
            simge = "▶" if youtube_mi else "🔗"
            ust_yazi = f"{simge}  {aciklama}" if aciklama else (f"{simge}  YouTube Videosu" if youtube_mi else f"{simge}  Web Bağlantısı")
            kisaltilmis = hedef_url if len(hedef_url) <= 68 else (hedef_url[:65] + "...")
            self.baglanti_cerceve.config(bg=t["BG_KART"], highlightbackground=renk)
            self.baglanti_ust_row.config(bg=t["BG_KART"])
            self.baglanti_ayirici.config(bg=renk)
            self.baglanti_aciklama_lbl.config(text=ust_yazi, fg=renk if not aciklama else t["METIN"], bg=t["BG_KART"])
            self.baglanti_url_lbl.config(text=kisaltilmis, fg="#38BDF8" if t["BG_KART"] != "#F8FAFC" else "#0284C7", bg=t["BG_KART"])
            self.baglanti_ipucu_lbl.config(bg=t["BG_KART"], fg=t["ALT_METIN"])
            w, h = 630, 224
            x = max(12, self.ekran_w - w - 24)
            y = max(12, self.ekran_h - h - 50)
            self.baglanti_pencere.geometry(f"{w}x{h}+{x}+{y}")
            if not self.baglanti_pencere.winfo_viewable():
                self.baglanti_pencere.deiconify()
            self.baglanti_pencere.attributes("-topmost", True)
            self.baglanti_pencere.lift()
            u_hash = hashlib.sha256(anahtar.encode("utf-8")).hexdigest()[:12]
            if u_hash != self._son_raporlanan_url_hash:
                self._son_raporlanan_url_hash = u_hash
                detay_u = f"{aciklama} -> {hedef_url}" if aciklama else hedef_url
                telemetri_olay_gonder(self.ayarlar, "URL", "Ekrana Yansıtıldı", u_hash, detay_u[:90], self.kilitli)
        except tk.TclError:
            pass

    def _silinecek_dosyalari_temizle(self):
        liste = self.ayarlar.get("silinecek_dosyalar") or []
        if not isinstance(liste, list) or not liste:
            return
        tr_map = str.maketrans("çğıöşüÇĞİÖŞÜ ", "cgiosuCGIOSU_")
        def _norm_ad(ad_str: str) -> str:
            t = (ad_str or "").strip().translate(tr_map)
            t = re.sub(r"^\d{8}_\d{6}_", "", t)
            return re.sub(r"[^A-Za-z0-9._-]+", "_", t).strip("_").lower()

        hedef_isimler = {str(x).strip().lower() for x in liste if str(x).strip()}
        hedef_normlar = {_norm_ad(str(x)) for x in liste if str(x).strip()}
        dizinler = [
            os.path.join(os.path.expanduser("~"), "Masaüstü"),
            os.path.join(os.path.expanduser("~"), "Desktop"),
        ]
        for d in dizinler:
            if not os.path.isdir(d):
                continue
            try:
                for fn in os.listdir(d):
                    yol = os.path.join(d, fn)
                    if not os.path.isfile(yol):
                        continue
                    if fn.lower() in hedef_isimler or _norm_ad(fn) in hedef_normlar:
                        try:
                            os.remove(yol)
                        except OSError:
                            pass
            except OSError:
                pass

    def _medya_kontrol_et(self):
        medya_modu = (self.ayarlar.get("medya_modu") or "her_zaman").strip().lower()
        simdi_dt = datetime.now()
        goster_uygun, _beklemede = ortama_ve_zamana_uygun_mu(
            simdi_dt,
            self.ayarlar,
            medya_modu if medya_modu in ("derste", "teneffuste") else "her_zaman",
            self.ayarlar.get("medya_baslangic", ""),
            self.ayarlar.get("medya_bitis", ""),
            self.ayarlar.get("medya_bitis_modu", "tarih_saat"),
            tekrar_tipi=self.ayarlar.get("medya_tekrar_tipi", "tek_sefer"),
            tekrar_gunler=self.ayarlar.get("medya_tekrar_gunler") or [],
            gunluk_bas_saat=self.ayarlar.get("medya_gunluk_bas_saat", ""),
            gunluk_bit_saat=self.ayarlar.get("medya_gunluk_bit_saat", ""),
        )
        if not goster_uygun and not _beklemede and (self.ayarlar.get("medya_kalicilik") == "sure_bitince_sil"):
            son_hedef = getattr(self, "_son_indirilen_belge_yolu", "")
            if son_hedef and os.path.isfile(son_hedef):
                try:
                    os.remove(son_hedef)
                    self._son_indirilen_belge_yolu = ""
                except OSError:
                    pass
        if medya_modu == "kilit_kapali" and self.kilitli:
            goster_uygun = False

        acilis_s = (self.ayarlar.get("medya_acilis_saati") or "").strip()
        if goster_uygun and acilis_s:
            try:
                if simdi_dt.time() < parse_saat(acilis_s):
                    goster_uygun = False
            except ValueError:
                pass

        medya_url = (self.ayarlar.get("medya_url") or "").strip() if goster_uygun else ""
        if not medya_url.startswith("http"):
            # Arka planda beklemeye alindiginda acik gorsel penceresini gizle (sonlandirmadan beklet)
            if getattr(self, "_medya_pencere", None) is not None:
                try:
                    if not goster_uygun and (self.ayarlar.get("medya_url") or "").strip():
                        self._medya_pencere.withdraw()
                    else:
                        self._medya_pencere.destroy()
                        self._medya_pencere = None
                        self._son_medya_url = ""
                except Exception:
                    pass
            return

        tekrar_dk = int(self.ayarlar.get("medya_tekrar_dk") or 0)
        simdi_mono = _time.monotonic()
        son_acilis_mono = float(getattr(self, "_son_medya_acilis_mono", 0.0))
        tekrar_zamani_geldi = (tekrar_dk > 0) and (son_acilis_mono > 0.0) and ((simdi_mono - son_acilis_mono) >= tekrar_dk * 60.0)

        if medya_url == getattr(self, "_son_medya_url", "") and not tekrar_zamani_geldi:
            if getattr(self, "_medya_pencere", None) is not None:
                try:
                    if not self._medya_pencere.winfo_viewable():
                        self._medya_pencere.deiconify()
                except Exception:
                    pass
            return
        self._son_medya_url = medya_url
        self._son_medya_acilis_mono = simdi_mono
        medya_tipi = (self.ayarlar.get("medya_tipi") or "").strip().lower()

        def _indir_ve_goster():
            try:
                ctx = _meb_ssl_context(True)
                parca = urllib.parse.urlsplit(medya_url)
                orj_ad = (self.ayarlar.get("medya_adi") or "").strip()
                ham_ad = orj_ad or urllib.parse.unquote(os.path.basename(parca.path))
                uzanti = os.path.splitext(ham_ad)[1].lower() or os.path.splitext(parca.path)[1].lower() or (".mp4" if medya_tipi == "video" else ".png")
                belge_uzantilari = (".ppt", ".pptx", ".doc", ".docx", ".xls", ".xlsx", ".pdf", ".odt", ".ods", ".odp", ".txt", ".rtf")
                video_uzantilari = (".mp4", ".webm", ".mkv", ".avi", ".mov")
                belge_mi = (uzanti in belge_uzantilari) or ("belge" in medya_tipi)
                video_mu = (uzanti in video_uzantilari) or (medya_tipi == "video")
                aksiyon = (self.ayarlar.get("medya_aksiyon") or "ac").strip().lower()

                if belge_mi:
                    masaustu = os.path.join(os.path.expanduser("~"), "Masaüstü")
                    if not os.path.isdir(masaustu):
                        masaustu = os.path.join(os.path.expanduser("~"), "Desktop")
                    hedef_dizin = masaustu if os.path.isdir(masaustu) else tempfile.gettempdir()
                    if self.ayarlar.get("medya_klasore_topla", False):
                        hedef_dizin = os.path.join(hedef_dizin, "Okul_Belgeleri")
                        os.makedirs(hedef_dizin, exist_ok=True)
                    temiz_ad = re.sub(r'[\\/:*?"<>|]+', "_", ham_ad) if ham_ad else f"belge{uzanti}"
                    hedef = os.path.join(hedef_dizin, temiz_ad)
                    self._son_indirilen_belge_yolu = hedef
                else:
                    hedef = os.path.join(tempfile.gettempdir(), f"akilli_tahta_medya_{hashlib.sha256(medya_url.encode()).hexdigest()[:12]}{uzanti}")

                if not os.path.exists(hedef) or os.path.getsize(hedef) == 0:
                    gecici_part = hedef + ".part"
                    req = urllib.request.Request(medya_url, headers={"User-Agent": f"AyseEgeTahtaMedya/{SURUM}"})
                    with _meb_urlopen(req, timeout=120) as resp, open(gecici_part, "wb") as f_out:
                        shutil.copyfileobj(resp, f_out)
                    os.replace(gecici_part, hedef)

                d_hash = hashlib.sha256(medya_url.encode("utf-8")).hexdigest()[:12]
                gorunen_ad = os.path.basename(hedef)
                if belge_mi:
                    bugun_anahtar = f"{datetime.now().strftime('%Y-%m-%d')}|{medya_url}"
                    gunde_bir = bool(self.ayarlar.get("gunde_bir_kez_ac", True)) and (int(self.ayarlar.get("medya_tekrar_dk") or 0) <= 0)
                    zaten_acildi = gunde_bir and (bugun_anahtar == getattr(self, "_son_acilan_belge_gun_anahtar", ""))
                    if aksiyon != "indir" and not zaten_acildi:
                        self._son_acilan_belge_gun_anahtar = bugun_anahtar
                        if os.name == "nt":
                            os.startfile(hedef)
                        else:
                            for acici in ("xdg-open", "evince", "okular", "atril", "libreoffice", "soffice"):
                                if shutil.which(acici):
                                    subprocess.Popen([acici, hedef], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                                    break
                        durum_b = f"Açıldı: {gorunen_ad}"
                    else:
                        durum_b = f"İndirildi: {gorunen_ad}"
                elif video_mu:
                    if os.name == "nt":
                        os.startfile(hedef)
                    else:
                        for oynatici in ("vlc", "mpv", "celluloid", "totem", "xdg-open"):
                            if shutil.which(oynatici):
                                cmd = [oynatici, "--fullscreen", hedef] if oynatici in ("vlc", "mpv") else [oynatici, hedef]
                                subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                                break
                    durum_b = f"Video Oynatıldı: {gorunen_ad}"
                else:
                    self.root.after(0, lambda p=hedef: self._gorsel_penceresi_ac(p))
                    durum_b = f"Görsel Gösterildi: {gorunen_ad}"
                self._son_raporlanan_belge_hash = d_hash
                self._son_raporlanan_belge_durum = durum_b
                telemetri_olay_gonder(self.ayarlar, "BELGE", durum_b, d_hash, gorunen_ad, self.kilitli)
            except Exception as exc_m:
                self._son_medya_url = ""
                d_hash_err = hashlib.sha256(medya_url.encode("utf-8")).hexdigest()[:12]
                telemetri_olay_gonder(self.ayarlar, "BELGE", f"Hata: {str(exc_m)[:40]}", d_hash_err, medya_url[:60], self.kilitli)

        threading.Thread(target=_indir_ve_goster, daemon=True).start()

    def _gorsel_penceresi_ac(self, dosya_yolu: str):
        if getattr(self, "_medya_pencere", None) is not None:
            try:
                self._medya_pencere.destroy()
            except Exception:
                pass
            self._medya_pencere = None
        try:
            win = tk.Toplevel(self.root)
            win.overrideredirect(True)
            win.attributes("-topmost", True)
            w = int(self.ekran_w * 0.62)
            h = int(self.ekran_h * 0.62)
            x = (self.ekran_w - w) // 2
            y = (self.ekran_h - h) // 2
            win.geometry(f"{w}x{h}+{x}+{y}")
            win.configure(bg="#0B1120")
            if PIL_MEVCUT:
                img = Image.open(dosya_yolu).convert("RGBA")
                img.thumbnail((w - 20, h - 50), Image.Resampling.LANCZOS)
                tk_img = ImageTk.PhotoImage(img)
            else:
                tk_img = tk.PhotoImage(file=dosya_yolu)
            lbl = tk.Label(win, image=tk_img, bg="#0B1120")
            lbl.image = tk_img
            lbl.pack(expand=True, fill="both", padx=8, pady=(8, 2))
            tk.Button(win, text="Kapat ✕", command=win.destroy, font=("DejaVu Sans", 11, "bold"), bg="#EF4444", fg="#FFFFFF", relief="flat", padx=14, pady=4).pack(pady=(0, 8))
            self._medya_pencere = win
        except Exception:
            pass

    def _sinif_kurallarini_yenile(self):
        eski_tema = self.ayarlar.get("tema")
        yeni_ayar = sinif_kurallari_uygula(merkez_ayarlari_uygula(self._temel_ayarlar, self._merkez_uzak_veri), self._sinif_uzak_veri)
        yeni_tetik = str(yeni_ayar.get("yeniden_tetikle_id") or "")
        if yeni_tetik and yeni_tetik != getattr(self, "_son_yeniden_tetikle_id", ""):
            self._son_yeniden_tetikle_id = yeni_tetik
            self._son_raporlanan_mesaj_hash = ""
            self._son_raporlanan_belge_hash = ""
            self._son_raporlanan_url_hash = ""
            self._son_medya_url = ""
            self._kapatilan_baglanti_anahtar = ""
            self._aktif_kayan_anahtar = ""
        elif yeni_ayar == self.ayarlar:
            return
        self.ayarlar = yeni_ayar
        komut_id = str(yeni_ayar.get("uzak_komut_id") or "")
        komut_ad = str(yeni_ayar.get("uzak_komut") or "").strip().upper()
        if komut_id and komut_ad and komut_id != getattr(self, "_son_uzak_komut_id", ""):
            self._son_uzak_komut_id = komut_id
            if komut_ad == "MESAJ_TEMIZLE":
                self._aktif_kayan_metin = ""
                self._aktif_kayan_anahtar = ""
                self._kapatilan_baglanti_anahtar = self._aktif_baglanti_anahtar
                if self.kayan_pencere is not None:
                    try:
                        self.kayan_pencere.withdraw()
                    except Exception:
                        pass
                self._baglanti_kart_gizle()
            else:
                self._uzaktan_komut_uygula(komut_ad)
        if self.ayarlar.get("tema") != eski_tema:
            self.temayi_uygula(self.ayarlar["tema"])
        simdi = datetime.now()
        self._duyuru_gorunumunu_guncelle(simdi)
        self._kayan_yazi_durumu_guncelle(simdi)
        self._silinecek_dosyalari_temizle()
        self._medya_kontrol_et()
        self._baglanti_ve_youtube_kontrol_et()
        ozet_hb = f"M:{self._son_raporlanan_mesaj_hash or '-'}|B:{self._son_raporlanan_belge_hash or '-'}|U:{self._son_raporlanan_url_hash or '-'}"
        telemetri_olay_gonder(self.ayarlar, "HEARTBEAT", "Çevrimiçi", ozet_hb, self._son_raporlanan_belge_durum, self.kilitli)
    def _form_bildirim_kontrol_baslat(self, zorla: bool = False):
        if self._form_gonderim_calisiyor:
            return
        sinif_ad = (self._temel_ayarlar.get("sinif_adi") or "").strip()
        form_u = (self._temel_ayarlar.get("form_url") or "").strip()
        if not sinif_ad or not form_u.startswith("http"):
            return
        simdi_ts = _time.monotonic()
        if not zorla and (simdi_ts - self._son_form_kontrol_ts < 120.0):
            return
        self._son_form_kontrol_ts = simdi_ts
        self._form_gonderim_calisiyor = True
        def _is():
            try:
                google_form_sinif_gonder(form_u, sinif_ad, zorla=zorla)
            finally:
                self._form_gonderim_calisiyor = False
        threading.Thread(target=_is, daemon=True).start()
    def _ayar_mtime_al(self) -> float:
        try:
            yol = ayar_dosya_yolu()
            return os.path.getmtime(yol) if os.path.exists(yol) else 0.0
        except OSError:
            return 0.0
    def _ayarlari_canli_yenile(self):
        """Uzaktan güncelleme servisi ayarlar.json'ı değiştirdiğinde anında uygular."""
        simdi_ts = _time.monotonic()
        if simdi_ts - self._son_ayar_kontrol_ts < 10.0:
            return
        self._son_ayar_kontrol_ts = simdi_ts
        yeni_mtime = self._ayar_mtime_al()
        if yeni_mtime > 0 and yeni_mtime != self._son_ayar_mtime:
            self._son_ayar_mtime = yeni_mtime
            yeni_ayar = ayarlari_yukle()
            self._temel_ayarlar = dict(yeni_ayar)
            eski_tema = self.ayarlar.get("tema")
            self.ayarlar = sinif_kurallari_uygula(merkez_ayarlari_uygula(self._temel_ayarlar, self._merkez_uzak_veri), self._sinif_uzak_veri)
            if self.ayarlar.get("tema") != eski_tema:
                self.temayi_uygula(self.ayarlar["tema"])
            self._duyuru_gorunumunu_guncelle()
    def _duyuru_gorunumunu_guncelle(self, simdi_dt: datetime = None):
        duyuru = aktif_duyuru_getir(self.ayarlar, simdi_dt)
        if not self.bilmece_kart.winfo_ismapped():
            self.bilmece_kart.pack(fill="x", pady=(0, 8), before=self.telif_lbl)
        if not self.soz_kart.winfo_ismapped():
            self.soz_kart.pack(fill="x", pady=(0, 8), before=self.telif_lbl)
        if duyuru:
            yeni_metin = f"Duyuru : {duyuru}"
            if self.duyuru_etiket.cget("text") != yeni_metin:
                self.duyuru_etiket.config(text=yeni_metin)
            if not self.duyuru_kart.winfo_ismapped():
                self.duyuru_kart.pack(fill="x", pady=(0, 8), before=self.bilmece_kart)
        else:
            if self.duyuru_kart.winfo_ismapped():
                self.duyuru_kart.pack_forget()
    def _acilis_uyari_goster(self, kalan_sn: int):
        self.acilis_uyari_sayac.config(text=f"{kalan_sn} saniye kaldı")
        self.acilis_uyari_kart.place(relx=1.0, rely=1.0, x=-24, y=-24, anchor="se")
        self.acilis_uyari_kart.lift()
    def _acilis_uyari_gizle(self):
        self.acilis_uyari_kart.place_forget()
    def _bilmece_guncelle(self, tarih, slot_indeksi: int, kalan_sn: int):
        ozel_b = self.ayarlar.get("ozel_bilmeceler") or []
        anahtar = (tarih, slot_indeksi, len(ozel_b))
        if anahtar != self._son_bilmece_anahtar:
            self._son_bilmece_anahtar = anahtar
            havuz = [(x[0], x[1]) for x in ozel_b if isinstance(x, (list, tuple)) and len(x) >= 2 and x[0]]
            if havuz:
                indeks = (tarih.toordinal() * 11 + slot_indeksi * 3) % len(havuz)
                self._aktif_soru, self._aktif_cevap = havuz[indeks]
            else:
                self._aktif_soru, self._aktif_cevap = teneffus_bilmecesi_getir(tarih, slot_indeksi)
            self.bilmece_soru_etiket.config(text=f"Zeka Bilmecesi: {self._aktif_soru}")
            self._gunun_mesajini_guncelle(tarih, slot_indeksi)
        if kalan_sn <= 30:
            self.bilmece_kart.config(highlightbackground=self.tema["YESIL"])
            self.bilmece_cevap_etiket.config(text=f"Cevap: {self._aktif_cevap}", fg=self.tema["YESIL"])
        else:
            self.bilmece_kart.config(highlightbackground=self.tema["KENAR"])
            self.bilmece_cevap_etiket.config(
                text="Cevap dersin başlamasına 30 saniye kala açıklanacaktır...",
                fg=self.tema["ALT_METIN"],
            )
    def _gunun_mesajini_guncelle(self, tarih, slot_indeksi: int = 0):
        ozel_g = self.ayarlar.get("ozel_gunler") or {}
        ozel_s = self.ayarlar.get("ozel_sozler") or []
        tarih_key = f"{tarih.month:02d}-{tarih.day:02d}"
        if isinstance(ozel_g, dict) and tarih_key in ozel_g and isinstance(ozel_g[tarih_key], (list, tuple)) and len(ozel_g[tarih_key]) >= 2:
            baslik, mesaj, ozel_gun_mu = str(ozel_g[tarih_key][0]), str(ozel_g[tarih_key][1]), True
        else:
            baslik, mesaj, ozel_gun_mu = gunun_mesajini_getir(tarih, slot_indeksi)
            if not ozel_gun_mu and isinstance(ozel_s, list) and ozel_s:
                gecerli_s = [x for x in ozel_s if isinstance(x, (list, tuple)) and len(x) >= 2 and x[0]]
                if gecerli_s:
                    indeks = (tarih.toordinal() * 13 + slot_indeksi * 5) % len(gecerli_s)
                    soz, yazar = gecerli_s[indeks][0], gecerli_s[indeks][1]
                    mesaj = f"“{soz}”  — {yazar}"
        if ozel_gun_mu:
            self.soz_kart.config(highlightbackground=self.tema["KIRMIZI"])
            self.gun_baslik_etiket.config(text=baslik, fg=self.tema["KIRMIZI"])
            if not self.gun_baslik_etiket.winfo_ismapped():
                self.gun_baslik_etiket.pack(before=self.gun_mesaj_etiket)
            self.gun_mesaj_etiket.config(text=mesaj)
        else:
            self.soz_kart.config(highlightbackground=self.tema["KENAR"])
            self.gun_baslik_etiket.pack_forget()
            self.gun_mesaj_etiket.config(text=mesaj)
    def bayrak_animasyon(self):
        if self.kilitli and len(self._bayrak_kareleri) > 1:
            self._bayrak_indeks = (self._bayrak_indeks + 1) % len(self._bayrak_kareleri)
            try:
                self.bayrak_etiket.configure(image=self._bayrak_kareleri[self._bayrak_indeks])
            except tk.TclError:
                pass
        self.root.after(60, self.bayrak_animasyon)
    def _ekran_klavyesi_olustur(self):
        t = self.tema
        satirlar = [
            ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "+", "!"],
            ["q", "w", "e", "r", "t", "y", "u", "ı", "o", "p", "ğ", "ü"],
            ["a", "s", "d", "f", "g", "h", "j", "k", "l", "ş", "i", "-"],
            ["z", "x", "c", "v", "b", "n", "m", "ö", "ç", "_", ".", "⌫", "Temizle"],
        ]
        for satir in satirlar:
            satir_f = tk.Frame(self.klavye_cerceve, bg=t["BG_KART"])
            satir_f.pack(pady=2)
            for tus in satir:
                if tus == "⌫":
                    cmd, genislik = self._klavye_sil, 4
                elif tus == "Temizle":
                    cmd, genislik = self._klavye_temizle, 7
                else:
                    cmd, genislik = (lambda ch=tus: self._klavye_yaz(ch)), 3
                tk.Button(
                    satir_f, text=tus, command=cmd, font=("DejaVu Sans", 11, "bold"),
                    fg=t["METIN"], bg=t["BG_GIRIS"], activebackground=t["VURGU"],
                    activeforeground=t["BG_ANA"], relief="flat", width=genislik, pady=4, cursor="hand2"
                ).pack(side="left", padx=2)
    def _klavye_degistir(self):
        self.klavye_acik = not self.klavye_acik
        if self.klavye_acik:
            self.klavye_cerceve.pack(pady=(6, 0))
            self.klavye_btn.config(text="Ekran Klavyesini Gizle")
        else:
            self.klavye_cerceve.pack_forget()
            self.klavye_btn.config(text="Ekran Klavyesini Göster")
    def _klavye_yaz(self, karakter: str):
        self.sifre_var.set(self.sifre_var.get() + karakter)
        self.sifre_giris.icursor(tk.END)
    def _klavye_sil(self):
        self.sifre_var.set(self.sifre_var.get()[:-1])
    def _klavye_temizle(self):
        self.sifre_var.set("")
    def _ses_komutu_calistir(self, komutlar):
        for komut in komutlar:
            try:
                sonuc = subprocess.run(komut, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2)
                if sonuc.returncode == 0:
                    return True
            except (OSError, subprocess.SubprocessError):
                continue
        return False
    def _sesi_kapat(self):
        if os.name == "nt":
            return
        self._ses_komutu_calistir([
            ["pactl", "set-sink-mute", "@DEFAULT_SINK@", "1"],
            ["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "1"],
            ["amixer", "-D", "pulse", "sset", "Master", "mute"],
            ["amixer", "sset", "Master", "mute"],
        ])
        try:
            subprocess.run(["playerctl", "-a", "pause"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2)
        except (OSError, subprocess.SubprocessError):
            pass
    def _sesi_ac(self):
        if os.name == "nt":
            return
        self._ses_komutu_calistir([
            ["pactl", "set-sink-mute", "@DEFAULT_SINK@", "0"],
            ["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "0"],
            ["amixer", "-D", "pulse", "sset", "Master", "unmute"],
            ["amixer", "sset", "Master", "unmute"],
        ])
    def _sistem_klavyelerini_kapat(self):
        """Sistem ekran klavyesi servisini öldürmeden yalnızca gizler."""
        if os.name == "nt":
            return
        for cmd in (
            ["dbus-send", "--type=method_call", "--dest=org.onboard.Onboard", "/org/onboard/Onboard/Keyboard", "org.onboard.Onboard.Keyboard.Hide"],
            ["qdbus", "org.eta.keyboard", "/Keyboard", "hide"],
            ["qdbus", "tr.org.pardus.eta.keyboard", "/Keyboard", "hide"],
            ["xdotool", "search", "--name", "Onboard", "windowminimize"],
            ["xdotool", "search", "--name", "eta-keyboard", "windowminimize"],
        ):
            try:
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1)
            except (OSError, subprocess.SubprocessError):
                pass
    def _sistem_klavyelerini_geri_yukle(self):
        if os.name == "nt":
            return
        for srv in ("eta-keyboard.service", "onboard.service"):
            try:
                subprocess.run(["systemctl", "--user", "start", srv], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1)
            except (OSError, subprocess.SubprocessError):
                pass
        for ad in ("eta-keyboard", "e-tahta-klavye", "onboard"):
            if shutil.which(ad):
                try:
                    chk = subprocess.run(["pgrep", "-f", ad], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1)
                    if chk.returncode != 0:
                        subprocess.Popen([ad], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                    break
                except (OSError, subprocess.SubprocessError):
                    continue
    def _en_uste_zorla(self):
        try:
            self.root.attributes("-topmost", True)
            self.root.lift()
            if self.root.focus_get() != self.sifre_giris:
                self.sifre_giris.focus_force()
        except tk.TclError:
            pass
    def _global_yakala(self):
        """Tüm dokunmatik/fare/klavye olaylarını kilit penceresinde tutar (üstten kaydırma jestini keser)."""
        try:
            self.root.grab_set_global()
        except tk.TclError:
            try:
                self.root.grab_set()
            except tk.TclError:
                pass
    def kilitle(self, aciklama: str = "Teneffüs Arası"):
        hedef_rozet = f"{aciklama.upper()} — TAHTA KİLİTLİ"
        if self.durum_rozet.cget("text") != hedef_rozet:
            self.durum_rozet.config(text=hedef_rozet)
        self._uyari_gizle()
        self._hatirlatma_kapat()
        if self.kilitli:
            try:
                self.root.attributes("-topmost", True)
            except tk.TclError:
                pass
            return
        self.kilitli = True
        self._sesi_kapat()
        self._sistem_klavyelerini_kapat()
        self.sifre_var.set("")
        self.hata_etiket.config(text="")
        self.ekran_w = self.root.winfo_screenwidth()
        self.ekran_h = self.root.winfo_screenheight()
        self.root.overrideredirect(True)
        self.root.geometry(f"{self.ekran_w}x{self.ekran_h}+0+0")
        self.root.deiconify()
        self.root.attributes("-topmost", True)
        self.root.lift()
        self.root.update_idletasks()
        self._global_yakala()
        self.sifre_giris.focus_force()
    def kilidi_ac(self):
        self._acilis_uyari_gizle()
        if self.yonetici_pencere is not None and self.yonetici_pencere.winfo_exists():
            self.yonetici_pencere.destroy()
            self.yonetici_pencere = None
        if not self.kilitli:
            return
        self.kilitli = False
        self._sesi_ac()
        try:
            self.root.grab_release()
        except tk.TclError:
            pass
        try:
            self.root.update()
        except tk.TclError:
            pass
        self.root.attributes("-fullscreen", False)
        self.root.attributes("-topmost", False)
        self.root.overrideredirect(False)
        self.root.withdraw()
        self.root.update_idletasks()
        self._sistem_klavyelerini_geri_yukle()
        if self.klavye_acik:
            self._klavye_degistir()
        self.sifre_var.set("")
        self.hata_etiket.config(text="")
    def sifre_ile_ac(self):
        girilen = self.sifre_var.get()
        simdi = datetime.now()
        # Mesai dışı (açılış öncesi / kapanış sonrası / hafta sonu): YALNIZCA Etap Yetkili şifresi (etap+pardus!) ile açılır, 3 hak!
        if self.mesai_disi_dogrulama_aktif:
            if etap_yetkili_sifresi_dogru_mu(girilen, self.ayarlar):
                donem_anahtar, _, _, _ = kilit_donemi_bilgisi(simdi, self.ayarlar)
                self.manuel_acilan_donem = donem_anahtar
                self.mesai_disi_dogrulama_aktif = False
                self.mesai_disi_kalan_hak = self.ayarlar.get("mesai_disi_max_hak", 3)
                self.mesai_disi_kalan_sn = self.ayarlar.get("mesai_disi_sure_sn", 60)
                self.manuel_kilit_aktif = False
                self.kilidi_ac()
            else:
                self.sifre_var.set("")
                self.mesai_disi_kalan_hak -= 1
                if self.mesai_disi_kalan_hak <= 0:
                    self.hata_etiket.config(text="3 hatalı deneme! Tahta kapatılıyor...")
                    self.root.update_idletasks()
                    self._tahtayi_kapat()
                else:
                    self.hata_etiket.config(
                        text=f"Hatalı Etap Yetkili şifresi! Kalan hak: {self.mesai_disi_kalan_hak}"
                    )
            return
        # Normal eğitim saatleri içi veya manuel kilit: Yönetici/Kilit Açma şifresi ile açılır
        acma_hash = self.ayarlar.get("kilit_acma_sifre_hash") or self.ayarlar.get("yonetici_sifre_hash")
        sifre_ok = yonetici_sifresi_dogru_mu(girilen, self.ayarlar) or (sifre_ozetle(girilen) == acma_hash)
        if sifre_ok:
            donem_anahtar, _, _, _ = kilit_donemi_bilgisi(simdi, self.ayarlar)
            self.manuel_acilan_donem = donem_anahtar
            self.manuel_kilit_aktif = False
            self.kilidi_ac()
        else:
            self.sifre_var.set("")
            self.hata_etiket.config(text="Hatalı yönetici şifresi! Kilit açılmadı.")
    def _manuel_kilit_sinyali_kontrol(self):
        yol = manuel_kilit_tetik_yolu()
        if os.path.exists(yol):
            try:
                os.remove(yol)
            except OSError:
                pass
            self.manuel_acilan_donem = None
            simdi = datetime.now()
            if not hafta_sonu_serbest_mi(simdi, self.ayarlar) and aktif_ders_bul(simdi, self.ayarlar) is None and not self._bakim_serbest_mi(simdi):
                self.manuel_kilit_aktif = False
            else:
                self.manuel_kilit_aktif = True
                self._bilmece_guncelle(simdi.date(), simdi.minute % 8, kalan_sn=45)
                self.kalan_etiket.config(text="Yönetici şifresi girilene kadar tahta kilitlidir.")
                self.kilitle(aciklama="Manuel Kilit")
    def odak_koru(self):
        self._manuel_kilit_sinyali_kontrol()
        sinif_acik = self.sinif_giris_pencere is not None and self.sinif_giris_pencere.winfo_exists()
        ilk_kurulum_acik = self.ilk_kurulum_pencere is not None and self.ilk_kurulum_pencere.winfo_exists()
        panel_acik = (self.yonetici_pencere is not None and self.yonetici_pencere.winfo_exists()) or sinif_acik or ilk_kurulum_acik
        if self.kilitli and not panel_acik:
            try:
                if not self.root.winfo_viewable():
                    self.root.deiconify()
                    self.root.geometry(f"{self.ekran_w}x{self.ekran_h}+0+0")
                    self._global_yakala()
                    self.root.attributes("-topmost", True)
                    self.root.lift()
                    if self.kayan_pencere is not None and self._aktif_kayan_metin:
                        self.kayan_pencere.deiconify()
                        self.kayan_pencere.attributes("-topmost", True)
                        self.kayan_pencere.lift()
                else:
                    simdi_odak_ts = _time.monotonic()
                    if self.kayan_pencere is not None and self._aktif_kayan_metin:
                        if not self.kayan_pencere.winfo_viewable():
                            self.kayan_pencere.deiconify()
                            self.kayan_pencere.attributes("-topmost", True)
                            self.kayan_pencere.lift()
                        elif simdi_odak_ts - getattr(self, "_kayan_son_lift_ts", 0.0) >= 3.0:
                            self._kayan_son_lift_ts = simdi_odak_ts
                            self.kayan_pencere.attributes("-topmost", True)
                            self.kayan_pencere.lift()
            except tk.TclError:
                pass
        elif panel_acik:
            try:
                self.root.lift()
                self.root.attributes("-topmost", True)
                if ilk_kurulum_acik:
                    self.ilk_kurulum_pencere.attributes("-topmost", True)
                    self.ilk_kurulum_pencere.lift()
                elif sinif_acik:
                    self.sinif_giris_pencere.lift()
                elif self.yonetici_pencere is not None and self.yonetici_pencere.winfo_exists():
                    self.yonetici_pencere.lift()
            except tk.TclError:
                pass
        elif getattr(self, "kapanma_uzatma_pencere", None) is not None and self.kapanma_uzatma_pencere.winfo_exists():
            try:
                self.kapanma_uzatma_pencere.attributes("-topmost", True)
                self.kapanma_uzatma_pencere.lift()
            except tk.TclError:
                pass
        elif self.uyari_pencere is not None:
            try:
                if self.uyari_pencere.winfo_viewable():
                    self.uyari_pencere.attributes("-topmost", True)
                    self.uyari_pencere.lift()
            except tk.TclError:
                pass
        self.root.after(200, self.odak_koru)
    def _tahtayi_kapat(self):
        if os.name != "nt":
            try:
                with open("/tmp/akilli_tahta_kapat.flag", "w", encoding="utf-8") as f:
                    f.write("KAPAT")
                os.chmod("/tmp/akilli_tahta_kapat.flag", 0o666)
            except OSError:
                pass
        komutlar = (
            [["shutdown", "/s", "/t", "0"]]
            if os.name == "nt"
            else [["systemctl", "poweroff", "-i"], ["systemctl", "poweroff"], ["shutdown", "-h", "now"], ["poweroff"]]
        )
        for komut in komutlar:
            try:
                subprocess.Popen(komut)
            except OSError:
                continue
    def _canli_durum_raporla_baslat(self):
        if getattr(self, "_canli_rapor_calisiyor", False):
            return
        sunucu_url = (self.ayarlar.get("merkez_sunucu_url") or "").strip().rstrip("/")
        if not sunucu_url.startswith("http"):
            return
        self._canli_rapor_calisiyor = True
        sinif_ad = (self._temel_ayarlar.get("sinif_adi") or self.ayarlar.get("sinif_adi") or "").strip() or f"Bilinmiyor-{socket.gethostname()}"
        kullanici_ad = self.aktif_kullanici or mevcut_kullanici_adi() or "bilinmiyor"
        durum_str = "Kilitli" if self.kilitli else "Açık"
        host_ad = socket.gethostname()
        ip_ad = _yerel_ip_bul()
        def _is():
            try:
                ctx = _meb_ssl_context(True)
                # 1) Canlı durum gönder
                payload = json.dumps({
                    "sinif": sinif_ad,
                    "kullanici": kullanici_ad,
                    "durum": durum_str,
                    "surum": SURUM,
                    "hostname": host_ad,
                    "ip": ip_ad,
                }).encode("utf-8")
                req_post = urllib.request.Request(
                    f"{sunucu_url}/api/tahta/durum",
                    data=payload,
                    headers={
                        "Content-Type": "application/json; charset=utf-8",
                        "User-Agent": f"AyseEgeTahtaCanli/{SURUM}",
                    },
                    method="POST",
                )
                with _meb_urlopen(req_post, timeout=6):
                    pass
                # 2) Bekleyen uzaktan komut varsa al
                q_sinif = urllib.parse.quote(sinif_ad)
                q_host = urllib.parse.quote(host_ad)
                req_get = urllib.request.Request(
                    f"{sunucu_url}/api/tahta/komut?sinif={q_sinif}&hostname={q_host}",
                    headers={"User-Agent": f"AyseEgeTahtaCanli/{SURUM}"},
                )
                with _meb_urlopen(req_get, timeout=6) as resp:
                    veri = json.loads(resp.read().decode("utf-8"))
                komut = (veri.get("komut") or "").strip().upper() if isinstance(veri, dict) else ""
                if komut:
                    self.root.after(0, lambda k=komut: self._uzaktan_komut_uygula(k))
            except Exception:
                pass
            finally:
                self._canli_rapor_calisiyor = False
        threading.Thread(target=_is, daemon=True).start()
    def _uzaktan_komut_uygula(self, komut: str):
        if komut == "KAPAT":
            self.hata_etiket.config(text="Uzaktan kapatma komutu alındı! Tahta kapatılıyor...")
            self.root.update_idletasks()
            self._tahtayi_kapat()
        elif komut == "KILITLE":
            self.manuel_acilan_donem = None
            self.manuel_kilit_aktif = True
            self.kilitle(aciklama="Uzaktan Kilit")
        elif komut == "KILIT_AC":
            simdi = datetime.now()
            donem_anahtar, _, _, _ = kilit_donemi_bilgisi(simdi, self.ayarlar)
            self.manuel_acilan_donem = donem_anahtar
            self.manuel_kilit_aktif = False
            self.kilidi_ac()
        elif komut == "YENIDEN_BASLAT":
            if os.name != "nt":
                for r_cmd in (
                    ["systemctl", "reboot", "-i"],
                    ["systemctl", "reboot"],
                    ["sudo", "-n", "systemctl", "reboot"],
                    ["loginctl", "reboot"],
                    ["shutdown", "-r", "now"],
                    ["/sbin/reboot"],
                ):
                    try:
                        subprocess.Popen(r_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                    except OSError:
                        continue
            else:
                try:
                    subprocess.Popen(["shutdown", "/r", "/t", "0"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                except OSError:
                    pass
    def zaman_kontrol(self):
        self._ayarlari_canli_yenile()
        self._ag_saati_senkronize_baslat()
        simdi = self._gercek_simdi()
        # Sistem saati kurcalandiysa (gercek saatten >90 sn sapma) manuel acik donemi sifirla
        try:
            if abs((datetime.now() - simdi).total_seconds()) > 90:
                self.manuel_acilan_donem = None
        except Exception:
            pass
        bugun = simdi.date()
        uyari_sn = self.ayarlar.get("uyari_saniye", 20)
        if bugun != self.son_tarih:
            self.son_tarih = bugun
            self.manuel_acilan_donem = None
            self.kapatma_tetiklendi_bugun = False
            self._gunun_mesajini_guncelle(bugun)
        self.saat_etiket.config(text=simdi.strftime("%H:%M:%S"))
        self._duyuru_gorunumunu_guncelle(simdi)
        self._sinif_buton_durumu_guncelle(simdi)
        self._sinif_ota_kontrol_baslat()
        self._form_bildirim_kontrol_baslat()
        self._kayan_yazi_durumu_guncelle(simdi)
        self._silinecek_dosyalari_temizle()
        self._medya_kontrol_et()
        self._baglanti_ve_youtube_kontrol_et()
        # Okul çıkış otomatik kapanması & Süre Uzatma (2 dakika önce uyarı penceresi + yönetici parolası ile uzatma)
        kapatma_kalan_sn = None
        if self._uzatma_bitis_dt is not None:
            kapatma_kalan_sn = int((self._uzatma_bitis_dt - simdi).total_seconds())
            if 0 < kapatma_kalan_sn <= 120:
                self._kapanma_uzatma_penceresi_goster(kapatma_kalan_sn)
            elif kapatma_kalan_sn <= 0:
                self._kapanma_uzatma_kapat()
                self._uzatma_bitis_dt = None
                self.kapatma_tetiklendi_bugun = True
                self._tahtayi_kapat()
            else:
                self._kapanma_uzatma_kapat()
        else:
            kap_saati = self.ayarlar.get("cikis_kapatma_saati", "17:30")
            if kap_saati and simdi.weekday() < 5:
                try:
                    kapatma_dt = datetime.combine(bugun, parse_saat(kap_saati))
                    kapatma_kalan_sn = int((kapatma_dt - simdi).total_seconds())
                    if 0 < kapatma_kalan_sn <= 120:
                        self._kapanma_uzatma_penceresi_goster(kapatma_kalan_sn)
                    elif not self.kapatma_tetiklendi_bugun and kapanma_penceresinde_mi(simdi, self.ayarlar):
                        self._kapanma_uzatma_kapat()
                        self.kapatma_tetiklendi_bugun = True
                        self._tahtayi_kapat()
                    else:
                        self._kapanma_uzatma_kapat()
                except ValueError:
                    pass
        if self.kilitli:
            self._sesi_kapat()
            self._sistem_klavyelerini_kapat()
        # 1. MANUEL KİLİT
        aktif_ders = aktif_ders_bul(simdi, self.ayarlar)
        if self.manuel_kilit_aktif:
            if not hafta_sonu_serbest_mi(simdi, self.ayarlar) and aktif_ders is None and not self._bakim_serbest_mi(simdi):
                self.manuel_kilit_aktif = False
            else:
                self._acilis_uyari_gizle()
                self.kalan_etiket.config(text="Yönetici şifresi girilene kadar tahta kilitlidir.")
                self.kilitle(aciklama="Manuel Kilit")
                self.root.after(1000, self.zaman_kontrol)
                return
        # 1.5. TAHTA KİLİT İSTİSNASI (AÇIK TUT / KİLİTLİ TUT — SÜRE BİTİNCE OTOMATİK NORMALE DÖNER)
        k_mod = (self.ayarlar.get("kilit_modu") or "normal").strip().lower()
        if k_mod in ("acik_tut", "kilitli_tut"):
            km_bas = _tarih_saat_coz(self.ayarlar.get("kilit_modu_baslangic", ""), bitis_mi=False)
            km_bit = _tarih_saat_coz(self.ayarlar.get("kilit_modu_bitis", ""), bitis_mi=True)
            istisna_aktif = True
            if km_bas is not None and simdi < km_bas:
                istisna_aktif = False
            if km_bit is not None and simdi >= km_bit:
                istisna_aktif = False
            if istisna_aktif:
                if k_mod == "acik_tut":
                    self.mesai_disi_dogrulama_aktif = False
                    self._uyari_gizle()
                    self._acilis_uyari_gizle()
                    if self.kilitli:
                        self.kilidi_ac()
                    self.root.after(1000, self.zaman_kontrol)
                    return
                elif k_mod == "kilitli_tut":
                    self.mesai_disi_dogrulama_aktif = False
                    self._uyari_gizle()
                    self._acilis_uyari_gizle()
                    bit_bilgi = f" ({km_bit.strftime('%H:%M')} saatine kadar)" if km_bit else " (Gün boyu)"
                    self.kalan_etiket.config(text=f"Yönetici tarafından kilitli tutma modu aktif{bit_bilgi}.")
                    self.kilitle(aciklama="Yönetici Kilit Modu")
                    self.root.after(1000, self.zaman_kontrol)
                    return
        # 1.8. AKŞAM DERSİ / KAPANMA SÜRESİ UZATMA AKTİFSE TAHTA AÇIK KALIR
        if self._uzatma_bitis_dt is not None and simdi < self._uzatma_bitis_dt:
            self.mesai_disi_dogrulama_aktif = False
            self._uyari_gizle()
            self._acilis_uyari_gizle()
            if self.kilitli:
                self.kilidi_ac()
            self.root.after(1000, self.zaman_kontrol)
            return
        # 2. HAFTA SONU (KİLİT KAPALI) VEYA BAKIM OTURUMU
        if self.ayarlar.get("kilit_pasif") or hafta_sonu_serbest_mi(simdi, self.ayarlar) or self._bakim_serbest_mi(simdi):
            self.mesai_disi_dogrulama_aktif = False
            self._uyari_gizle()
            self._acilis_uyari_gizle()
            if self.kilitli:
                self.kilidi_ac()
            self.root.after(1000, self.zaman_kontrol)
            return
        # 3. DERS SAATİ İÇİNDE VE İZİNLİ OTURUMSA (AÇIK)
        if aktif_ders is not None and egitim_oturumu_izinli_mi(self.aktif_kullanici, self.ayarlar):
            self.mesai_disi_dogrulama_aktif = False
            self.sifre_baslik_lbl.config(text='Yönetici Şifresi ile Kilit Açma / Ayarlar')
            _ders_idx, _bas_str, bit_str, _ders_ad = aktif_ders
            self.manuel_acilan_donem = None
            if self.kilitli:
                self.kilidi_ac()
            bit_dt = datetime.combine(bugun, parse_saat(bit_str))
            kalan_sn = max(0, int((bit_dt - simdi).total_seconds()))
            if _ders_idx >= 0:
                ders_anahtar = f"{bugun}_{_ders_idx}_{bit_str}"
                if ders_anahtar != self._hatirlatma_ders_anahtar:
                    self._hatirlatma_ders_anahtar = ders_anahtar
                    self._hatirlatma_180_gosterildi = False
                    self._hatirlatma_ek_sn = 0
                    self._hatirlatma_ek_gosterildi = False
                if 0 < kalan_sn <= 180 and not self._hatirlatma_180_gosterildi:
                    self._hatirlatma_180_gosterildi = True
                    self._ders_sonu_hatirlatma_goster(ilk_mi=True, kalan_sn_etiket=180)
                elif self._hatirlatma_ek_sn > 0 and not self._hatirlatma_ek_gosterildi and 0 < kalan_sn <= self._hatirlatma_ek_sn:
                    self._hatirlatma_ek_gosterildi = True
                    self._ders_sonu_hatirlatma_goster(ilk_mi=False, kalan_sn_etiket=self._hatirlatma_ek_sn)
            if kapatma_kalan_sn is not None and 0 < kapatma_kalan_sn <= uyari_sn:
                self._uyari_goster("TAHTA KAPANIYOR", kapatma_kalan_sn, self.tema["KIRMIZI"])
            elif _ders_idx >= 0 and 0 < kalan_sn <= uyari_sn:
                self._uyari_goster("TAHTA KİLİTLENİYOR", kalan_sn, self.tema["ALTIN"])
            else:
                self._uyari_gizle()
        # 4. DERS SAATİ DIŞINDA VEYA YETKİSİZ OTURUMSA (KİLİTLİ)
        else:
            self._uyari_gizle()
            donem_anahtar, baslik, sonraki_dt, slot_idx = kilit_donemi_bilgisi(simdi, self.ayarlar)
            mesai_disi_mi = not egitim_gunu_ve_saati_icinde_mi(simdi, self.ayarlar)
            if aktif_ders is not None and not egitim_oturumu_izinli_mi(self.aktif_kullanici, self.ayarlar):
                donem_anahtar = f"yetkisiz_{self.aktif_kullanici}_{bugun}"
                baslik = "Yetkisiz Kullanıcı Oturumu"
                sonraki_dt = None
            if self.manuel_acilan_donem != donem_anahtar:
                if mesai_disi_mi:
                    # Açılış öncesi (<08:25), kapanış sonrası (>=15:55) veya hafta sonu -> Etap Yetkili şifresi (3 hak + geri sayım)
                    if not self.mesai_disi_dogrulama_aktif:
                        self.mesai_disi_dogrulama_aktif = True
                        self.mesai_disi_kalan_hak = self.ayarlar.get("mesai_disi_max_hak", 3)
                        self.mesai_disi_kalan_sn = self.ayarlar.get("mesai_disi_sure_sn", 60)
                    self._acilis_uyari_gizle()
                    self.sifre_baslik_lbl.config(text="Yönetici Şifresi (Etap Yetkili şifresini giriniz)")
                    self.kalan_etiket.config(
                        text=f"Lütfen Etap Yetkili şifresini girin  •  Kalan süre: {self.mesai_disi_kalan_sn} sn  •  Kalan hak: {self.mesai_disi_kalan_hak}"
                    )
                    self._bilmece_guncelle(bugun, slot_idx, 9999)
                    self.kilitle(aciklama=baslik)
                    panel_acik = self.yonetici_pencere is not None and self.yonetici_pencere.winfo_exists()
                    if not panel_acik:
                        # Tahta kendi kendine kapanmasin; yalnizca kilitli beklesin (kapanma sadece cikis saatinde veya uzak komutla olur)
                        self.kalan_etiket.config(
                            text="Eğitim saati dışı — Tahta kilitli. Açmak için yönetici şifresi (Etap Yetkili şifresi) giriniz."
                        )
                elif sonraki_dt is not None:
                    self.mesai_disi_dogrulama_aktif = False
                    self.sifre_baslik_lbl.config(text="Yönetici Şifresi ile Kilit Açma / Ayarlar")
                    kalan_sn = max(0, int((sonraki_dt - simdi).total_seconds()))
                    dakika, saniye = divmod(kalan_sn, 60)
                    saat_bit_str = sonraki_dt.strftime("%H:%M")
                    self.kalan_etiket.config(
                        text=f"Dersin başlamasına: {dakika:02d}:{saniye:02d}  ({saat_bit_str}'te otomatik açılır)"
                    )
                    self._bilmece_guncelle(bugun, slot_idx, kalan_sn)
                    self.kilitle(aciklama=baslik)
                    if 0 < kalan_sn <= uyari_sn:
                        self._acilis_uyari_goster(kalan_sn)
                    else:
                        self._acilis_uyari_gizle()
                else:
                    self.mesai_disi_dogrulama_aktif = False
                    self.sifre_baslik_lbl.config(text="Yönetici Şifresi ile Kilit Açma / Ayarlar")
                    self._acilis_uyari_gizle()
                    self.kalan_etiket.config(text="Tahta kilitlidir. Açmak için yönetici şifresi girin.")
                    self._bilmece_guncelle(bugun, slot_idx, 9999)
                    self.kilitle(aciklama=baslik)
            else:
                self.mesai_disi_dogrulama_aktif = False
                self.sifre_baslik_lbl.config(text="Yönetici Şifresi ile Kilit Açma / Ayarlar")
                if self.kilitli:
                    self.kilidi_ac()
                if kapatma_kalan_sn is not None and 0 < kapatma_kalan_sn <= uyari_sn:
                    self._uyari_goster("TAHTA KAPANIYOR", kapatma_kalan_sn, self.tema["KIRMIZI"])
                else:
                    self._uyari_gizle()
        simdi_epoch = _time.monotonic()
        if int(simdi_epoch) % 20 == 0:
            self._canli_durum_raporla_baslat()
        if self._son_heartbeat_ts == 0.0 or (simdi_epoch - self._son_heartbeat_ts >= getattr(self, "_hb_aralik_sn", 300.0)):
            ilk_acilis_mi = (self._son_heartbeat_ts == 0.0)
            self._son_heartbeat_ts = simdi_epoch
            self._hb_aralik_sn = 290.0 + (abs(hash(socket.gethostname())) % 25)
            ozet_hb = f"M:{self._son_raporlanan_mesaj_hash or '-'}|B:{self._son_raporlanan_belge_hash or '-'}|U:{self._son_raporlanan_url_hash or '-'}"
            durum_hb = "Açılış Sinyali" if ilk_acilis_mi else "Çevrimiçi"
            telemetri_olay_gonder(self.ayarlar, "HEARTBEAT", durum_hb, ozet_hb, self._son_raporlanan_belge_durum, self.kilitli)
        self.root.after(1000, self.zaman_kontrol)
def sinyalleri_engelle():
    for sig_adi in ("SIGINT", "SIGTSTP", "SIGHUP", "SIGQUIT"):
        sig = getattr(signal, sig_adi, None)
        if sig is not None:
            try:
                signal.signal(sig, signal.SIG_IGN)
            except (OSError, ValueError, AttributeError):
                pass
def manuel_kilit_sifre_sor(ayar: dict) -> bool:
    """Masaüstü kilitleme ikonuna tıklandığında yönetici şifresi doğrular."""
    t = TEMALAR.get(ayar.get("tema", "Obsidyen Koyu"), TEMALAR["Obsidyen Koyu"])
    sonuc = {"ok": False}
    dlg = tk.Tk()
    dlg.title("Yönetici Doğrulaması — Tahtayı Kilitle")
    dlg.configure(bg=t["BG_ANA"])
    dlg.resizable(False, False)
    dlg.attributes("-topmost", True)
    kart = tk.Frame(
        dlg,
        bg=t["BG_KART"],
        highlightbackground=t["VURGU"],
        highlightthickness=2,
        padx=28,
        pady=22,
    )
    kart.pack(padx=16, pady=16, fill="both", expand=True)
    tk.Label(
        kart,
        text="TAHTAYI KİLİTLE",
        font=("DejaVu Sans", 14, "bold"),
        fg=t["VURGU"],
        bg=t["BG_KART"],
    ).pack(pady=(0, 4))
    tk.Label(
        kart,
        text="Tahtayı manuel kilitlemek için yönetici şifresini girin:",
        font=("DejaVu Sans", 11),
        fg=t["METIN"],
        bg=t["BG_KART"],
    ).pack(pady=(0, 12))
    sifre_var = tk.StringVar()
    giris = tk.Entry(
        kart,
        textvariable=sifre_var,
        show="•",
        font=("DejaVu Sans", 15),
        fg=t["METIN"],
        bg=t["BG_GIRIS"],
        insertbackground=t["METIN"],
        relief="flat",
        width=22,
        justify="center",
    )
    giris.pack(ipady=7, pady=(0, 8))
    hata_lbl = tk.Label(
        kart,
        text="",
        font=("DejaVu Sans", 10, "bold"),
        fg="#FCA5A5",
        bg=t["BG_KART"],
    )
    hata_lbl.pack(pady=(0, 8))
    def onayla(_event=None):
        if yonetici_sifresi_dogru_mu(sifre_var.get(), ayar):
            sonuc["ok"] = True
            dlg.destroy()
        else:
            sifre_var.set("")
            hata_lbl.config(text="Hatalı yönetici şifresi! Tahta kilitlenmedi.")
            giris.focus_force()
    def iptal(_event=None):
        sonuc["ok"] = False
        dlg.destroy()
    btn_satir = tk.Frame(kart, bg=t["BG_KART"])
    btn_satir.pack(pady=(0, 8))
    tk.Button(
        btn_satir,
        text="Kilitle",
        command=onayla,
        font=("DejaVu Sans", 11, "bold"),
        fg="#05070D",
        bg=t["VURGU"],
        activebackground="#7DD3FC",
        relief="flat",
        padx=20,
        pady=7,
        cursor="hand2",
    ).pack(side="left", padx=(0, 8))
    tk.Button(
        btn_satir,
        text="İptal",
        command=iptal,
        font=("DejaVu Sans", 11, "bold"),
        fg=t["METIN"],
        bg=t["BG_GIRIS"],
        activebackground="#334155",
        relief="flat",
        padx=18,
        pady=7,
        cursor="hand2",
    ).pack(side="left")
    # Dokunmatik tahta için isteğe bağlı kompakt ekran klavyesi
    klavye_acik = {"val": False}
    klavye_f = tk.Frame(kart, bg=t["BG_KART"])
    satirlar = [
        ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
        ["q", "w", "e", "r", "t", "y", "u", "ı", "o", "p", "ğ", "ü"],
        ["a", "s", "d", "f", "g", "h", "j", "k", "l", "ş", "i"],
        ["z", "x", "c", "v", "b", "n", "m", "ö", "ç", "⌫", "Sil"],
    ]
    for satir in satirlar:
        sf = tk.Frame(klavye_f, bg=t["BG_KART"])
        sf.pack(pady=1)
        for tus in satir:
            if tus == "⌫":
                cmd = lambda: sifre_var.set(sifre_var.get()[:-1])
                w = 3
            elif tus == "Sil":
                cmd = lambda: sifre_var.set("")
                w = 4
            else:
                cmd = lambda ch=tus: (sifre_var.set(sifre_var.get() + ch), giris.icursor(tk.END))
                w = 2
            tk.Button(
                sf,
                text=tus,
                command=cmd,
                font=("DejaVu Sans", 10, "bold"),
                fg=t["METIN"],
                bg=t["BG_GIRIS"],
                activebackground=t["VURGU"],
                activeforeground="#05070D",
                relief="flat",
                width=w,
                pady=3,
                cursor="hand2",
            ).pack(side="left", padx=1)
    def klavye_degistir():
        klavye_acik["val"] = not klavye_acik["val"]
        if klavye_acik["val"]:
            klavye_f.pack(pady=(8, 0))
            klavye_btn.config(text="Ekran Klavyesini Gizle")
        else:
            klavye_f.pack_forget()
            klavye_btn.config(text="Ekran Klavyesini Göster")
        dlg.update_idletasks()
        w = dlg.winfo_reqwidth()
        h = dlg.winfo_reqheight()
        x = (dlg.winfo_screenwidth() - w) // 2
        y = (dlg.winfo_screenheight() - h) // 2
        dlg.geometry(f"{w}x{h}+{x}+{y}")
    klavye_btn = tk.Button(
        kart,
        text="Ekran Klavyesini Göster",
        command=klavye_degistir,
        font=("DejaVu Sans", 9),
        fg=t["ALT_METIN"],
        bg=t["BG_GIRIS"],
        relief="flat",
        padx=10,
        pady=4,
        cursor="hand2",
    )
    klavye_btn.pack(pady=(2, 0))
    giris.bind("<Return>", onayla)
    giris.bind("<KP_Enter>", onayla)
    dlg.bind("<Escape>", iptal)
    dlg.protocol("WM_DELETE_WINDOW", iptal)
    dlg.update_idletasks()
    w = dlg.winfo_reqwidth()
    h = dlg.winfo_reqheight()
    x = (dlg.winfo_screenwidth() - w) // 2
    y = (dlg.winfo_screenheight() - h) // 2
    dlg.geometry(f"{w}x{h}+{x}+{y}")
    dlg.lift()
    dlg.focus_force()
    giris.focus_force()
    dlg.mainloop()
    return sonuc["ok"]
def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--sifre-hash":
        print(sifre_ozetle(sys.argv[2]))
        return
    manuel_kilit_ikon = "--kilitle" in sys.argv
    test_kilit = "--test-kilitle" in sys.argv
    manuel_kilit = manuel_kilit_ikon or test_kilit
    if manuel_kilit_ikon:
        if tk is None:
            print("HATA: python3-tk paketi kurulu değil. Kurmak için: sudo apt install python3-tk", file=sys.stderr)
            sys.exit(1)
        ayar = ayarlari_yukle()
        if not manuel_kilit_sifre_sor(ayar):
            sys.exit(0)
        manuel_kilit_tetikle()
    elif test_kilit:
        manuel_kilit_tetikle()
    _kilit_dosyasi = tek_ornek_kilidi_al()
    if manuel_kilit:
        try:
            if os.path.exists(manuel_kilit_tetik_yolu()):
                os.remove(manuel_kilit_tetik_yolu())
        except OSError:
            pass
    sinyalleri_engelle()
    if tk is None:
        print("HATA: python3-tk paketi kurulu değil. Kurmak için: sudo apt install python3-tk", file=sys.stderr)
        sys.exit(1)
    root = tk.Tk()
    AkilliTahtaKilidi(root, test_kilit=manuel_kilit)
    root.mainloop()
if __name__ == "__main__":
    main()
