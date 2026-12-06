OZANLAR ODASI – KÜLTÜR ARŞİVİ 1.0
===================================

Bu paket Windows üzerinde EXE üretmek için hazırlanmıştır.
Bu çalışma ortamında Windows EXE derlemesi yapılamadığı için hazır EXE yerine
Windows'ta tek tıklamayla EXE oluşturan dosyalar pakete eklenmiştir.

WINDOWS'TA EXE OLUŞTURMA
1. ZIP'i bir Windows 10/11 bilgisayarda klasöre çıkarın.
2. Python 3.10 veya üzerini bir kez kurun. (Yalnızca EXE'yi üretecek bilgisayarda gerekir.)
3. EXE_OLUSTUR.bat dosyasına çift tıklayın.
4. İşlem tamamlanınca dist klasöründeki OzanlarOdasi.exe dosyası hazır olur.
5. Bu EXE'yi Python kurulu olmayan diğer Windows bilgisayarlara gönderebilirsiniz.

TEK DOSYALIK KURULUM SİHİRBAZI
- Inno Setup 6 kuruluysa EXE_OLUSTUR.bat sonunda Output klasöründe
  OzanlarOdasi_Kurulum_1_0.exe oluşturulur.
- Inno Setup olmadan da dist\OzanlarOdasi.exe doğrudan çalıştırılabilir.

PROGRAM ÖZELLİKLERİ
- Türkçe arayüz ve koyu bordo yan menü
- Kullanıcının gönderdiği çizim üst banner olarak paketlenmiştir
- Ozan/sanatçı kayıtları, doğum ve ölüm tarihleri, biyografi, eser, fotoğraf ve kaynak
- Anma takvimi ve yaklaşan yıl dönümleri
- Bildirimler (program açıkken)
- Yönetim paneli: Hakkımızda metni, sosyal medya bağlantıları, banner değiştirme,
  isteğe bağlı yönetici şifresi
- Paylaşım metni hazırlama ve panoya kopyalama
- Veritabanı yedekleme/geri yükleme ve CSV dışa aktarma

VERİLER
Arşiv verileri %APPDATA%\OzanlarOdasi\ozanlar.db konumunda saklanır.
Programı kaldırmak uygulama veritabanını otomatik silmez.
Düzenli yedek alın.

BİLİNEN SINIRLAR
- Bu 1.0 sürümünde hatırlatmaların çalışması için uygulama açık olmalıdır.
- Yönetici şifresi yerel kullanım kolaylığı için temel erişim kontrolüdür;
  hassas veriler için güçlü bir güvenlik sınırı olarak değerlendirilmemelidir.
- Sosyal medya bağlantıları Hakkımızda ekranında tıklanarak açılır.


GÖRSEL ARŞİVİ VE DEPOLAMA
- Yüklenen ozan fotoğrafları %APPDATA%\OzanlarOdasi\Gorseller klasörüne kopyalanır.
- Fotoğraflar 4:5 portre oranına getirilir, 720 x 900 piksel boyutunda JPEG olarak
  sıkıştırılır (kalite %76). Kaynak fotoğrafın kendisi değiştirilmez.
- Banner görselleri en fazla 1440 x 420 piksele küçültülerek JPEG olarak saklanır.
- Böylece yüzlerce fotoğrafın disk alanı kullanımını makul tutmak hedeflenir.
- Yüklenen görseller uygulama dışındaki kaynak klasörlerinden bağımsız hale gelir.
- Not: Bu sürümde veritabanı yedeği ve görsel klasörü ayrı tutulur; tam taşıma/yedekleme
  için Gorseller klasörünü de yedek dosyanızla birlikte kopyalayın.

PYTHON KURMADAN EXE ALMA
- ZIP içindeki .github/workflows/windows-exe.yml dosyası, GitHub Actions
  kullanarak Windows üzerinde EXE ve kurulum dosyası üretir.
- Ayrıntılı Türkçe yönergeler için EXE_YAPMA_PYTHON_GEREKTIRMEZ.txt dosyasına bakın.
