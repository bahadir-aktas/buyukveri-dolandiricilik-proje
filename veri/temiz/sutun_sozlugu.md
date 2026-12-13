# Sütun Sözlüğü

## Veri setinin yapısı

- Eğitim: 472432 işlem
- Test: 118108 işlem
- Toplam sütun: 124
- Zorunlu sütun: 14
- Ek sütun: 110

| ad | tur | zorunlu | bosluk_orani_egitim | anlam | gerekce |
|---|---|---|---:|---|---|
| TransactionID | long | true | %0.0000 | Benzersiz işlem kimliği | Proje anlaşması 1.2 gereği zorunlu |
| TransactionDT | long | true | %0.0000 | Referansa göre geçen saniye | Proje anlaşması 1.2 gereği zorunlu |
| olay_zamani | timestamp | true | %0.0000 | Üretilmiş UTC işlem zamanı | Proje anlaşması 1.2 gereği zorunlu |
| isFraud | int | true | %0.0000 | Dolandırıcılık etiketi (0/1) | Proje anlaşması 1.2 gereği zorunlu; yalnızca etiket, model girdisi değil |
| TransactionAmt | double | true | %0.0000 | İşlem tutarı | Proje anlaşması 1.2 gereği zorunlu |
| ProductCD | string | true | %0.0000 | Ürün kodu | Proje anlaşması 1.2 gereği zorunlu |
| card1 | double | true | %0.0000 | Anonim kart özelliği | Proje anlaşması 1.2 gereği zorunlu |
| card2 | double | true | %1.4870 | Anonim kart özelliği | Proje anlaşması 1.2 gereği zorunlu |
| card3 | double | true | %0.1742 | Anonim kart özelliği | Proje anlaşması 1.2 gereği zorunlu |
| card4 | string | true | %0.1763 | Kart markası | Proje anlaşması 1.2 gereği zorunlu |
| card5 | double | true | %0.6674 | Anonim kart özelliği | Proje anlaşması 1.2 gereği zorunlu |
| card6 | string | true | %0.1753 | Kart türü | Proje anlaşması 1.2 gereği zorunlu |
| addr1 | double | true | %11.3796 | Anonim adres bilgisi | Proje anlaşması 1.2 gereği zorunlu |
| kart_id | string | true | %0.0000 | Üretilmiş kart grubu kimliği | Proje anlaşması 1.2 gereği zorunlu |
| addr2 | double | false | %11.3796 | Anonim adres bilgisi | Görece düşük boşluk oranı; etiket korelasyonu=-0.0353; boş-dolu fraud farkı=8.898 puan |
| P_emaildomain | string | false | %15.5760 | Alıcının e-posta alan adı | Görece düşük boşluk oranı; boş-dolu fraud farkı=0.629 puan |
| C1 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=0.0302 |
| C2 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=0.0366 |
| C3 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=-0.0068 |
| C4 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=0.0297 |
| C5 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=-0.0318 |
| C6 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=0.0204 |
| C7 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=0.0295 |
| C8 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=0.0324 |
| C9 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=-0.0333 |
| C10 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=0.0292 |
| C11 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=0.0272 |
| C12 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=0.0331 |
| C13 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=-0.0088 |
| C14 | double | false | %0.0000 | anonim — veri sahibi açıklamamış | Boş değer yok; etiket korelasyonu=0.0080 |
| D1 | double | false | %0.1981 | anonim — veri sahibi açıklamamış | Diğer D sütunlarına göre düşük boşluk; etiket korelasyonu=-0.0652; boş-dolu fraud farkı=0.630 puan |
| D4 | double | false | %29.5861 | anonim — veri sahibi açıklamamış | Diğer D sütunlarına göre düşük boşluk; etiket korelasyonu=-0.0646; boş-dolu fraud farkı=0.153 puan |
| D10 | double | false | %14.0530 | anonim — veri sahibi açıklamamış | Diğer D sütunlarına göre düşük boşluk; etiket korelasyonu=-0.0680; boş-dolu fraud farkı=1.674 puan |
| D15 | double | false | %16.4606 | anonim — veri sahibi açıklamamış | Diğer D sütunlarına göre düşük boşluk; etiket korelasyonu=-0.0753; boş-dolu fraud farkı=1.411 puan |
| M1 | string | false | %50.4401 | anonim — veri sahibi açıklamamış | Boşluk ve kategori bilgisi korunmuştur; boş-dolu fraud farkı=2.991 puan |
| M2 | string | false | %50.4401 | anonim — veri sahibi açıklamamış | Boşluk ve kategori bilgisi korunmuştur; boş-dolu fraud farkı=2.991 puan |
| M3 | string | false | %50.4401 | anonim — veri sahibi açıklamamış | Boşluk ve kategori bilgisi korunmuştur; boş-dolu fraud farkı=2.991 puan |
| M4 | string | false | %48.0897 | anonim — veri sahibi açıklamamış | Boşluk ve kategori bilgisi korunmuştur; boş-dolu fraud farkı=3.166 puan |
| M5 | string | false | %60.0116 | anonim — veri sahibi açıklamamış | Boşluk ve kategori bilgisi korunmuştur; boş-dolu fraud farkı=0.468 puan |
| M6 | string | false | %29.9334 | anonim — veri sahibi açıklamamış | Boşluk ve kategori bilgisi korunmuştur; boş-dolu fraud farkı=4.739 puan |
| M7 | string | false | %63.4970 | anonim — veri sahibi açıklamamış | Boşluk ve kategori bilgisi korunmuştur; boş-dolu fraud farkı=2.405 puan |
| M8 | string | false | %63.4957 | anonim — veri sahibi açıklamamış | Boşluk ve kategori bilgisi korunmuştur; boş-dolu fraud farkı=2.405 puan |
| M9 | string | false | %63.4957 | anonim — veri sahibi açıklamamış | Boşluk ve kategori bilgisi korunmuştur; boş-dolu fraud farkı=2.405 puan |
| V95 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0935; boş-dolu fraud farkı=1.641 puan |
| V96 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0245; boş-dolu fraud farkı=1.641 puan |
| V97 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0658; boş-dolu fraud farkı=1.641 puan |
| V98 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0298; boş-dolu fraud farkı=1.641 puan |
| V99 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=-0.0090; boş-dolu fraud farkı=1.641 puan |
| V100 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0192; boş-dolu fraud farkı=1.641 puan |
| V101 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.1009; boş-dolu fraud farkı=1.641 puan |
| V102 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0408; boş-dolu fraud farkı=1.641 puan |
| V103 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0734; boş-dolu fraud farkı=1.641 puan |
| V104 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0221; boş-dolu fraud farkı=1.641 puan |
| V105 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0247; boş-dolu fraud farkı=1.641 puan |
| V106 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0278; boş-dolu fraud farkı=1.641 puan |
| V107 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0018; boş-dolu fraud farkı=1.641 puan |
| V108 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.1066; boş-dolu fraud farkı=1.641 puan |
| V109 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0666; boş-dolu fraud farkı=1.641 puan |
| V110 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0901; boş-dolu fraud farkı=1.641 puan |
| V111 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.1298; boş-dolu fraud farkı=1.641 puan |
| V112 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.1132; boş-dolu fraud farkı=1.641 puan |
| V113 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.1239; boş-dolu fraud farkı=1.641 puan |
| V114 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.1015; boş-dolu fraud farkı=1.641 puan |
| V115 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0636; boş-dolu fraud farkı=1.641 puan |
| V116 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0866; boş-dolu fraud farkı=1.641 puan |
| V117 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0582; boş-dolu fraud farkı=1.641 puan |
| V118 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0463; boş-dolu fraud farkı=1.641 puan |
| V119 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0553; boş-dolu fraud farkı=1.641 puan |
| V120 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0255; boş-dolu fraud farkı=1.641 puan |
| V121 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0144; boş-dolu fraud farkı=1.641 puan |
| V122 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0214; boş-dolu fraud farkı=1.641 puan |
| V123 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.1482; boş-dolu fraud farkı=1.641 puan |
| V124 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0940; boş-dolu fraud farkı=1.641 puan |
| V125 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.1310; boş-dolu fraud farkı=1.641 puan |
| V126 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0184; boş-dolu fraud farkı=1.641 puan |
| V127 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0302; boş-dolu fraud farkı=1.641 puan |
| V128 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0352; boş-dolu fraud farkı=1.641 puan |
| V129 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0130; boş-dolu fraud farkı=1.641 puan |
| V130 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0076; boş-dolu fraud farkı=1.641 puan |
| V131 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0295; boş-dolu fraud farkı=1.641 puan |
| V132 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0290; boş-dolu fraud farkı=1.641 puan |
| V133 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0380; boş-dolu fraud farkı=1.641 puan |
| V134 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0434; boş-dolu fraud farkı=1.641 puan |
| V135 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0022; boş-dolu fraud farkı=1.641 puan |
| V136 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0112; boş-dolu fraud farkı=1.641 puan |
| V137 | double | false | %0.0205 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0065; boş-dolu fraud farkı=1.641 puan |
| V279 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0697; boş-dolu fraud farkı=13.153 puan |
| V280 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0475; boş-dolu fraud farkı=13.153 puan |
| V281 | double | false | %0.1981 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0737; boş-dolu fraud farkı=0.630 puan |
| V282 | double | false | %0.1981 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.1035; boş-dolu fraud farkı=0.630 puan |
| V283 | double | false | %0.1981 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.1141; boş-dolu fraud farkı=0.630 puan |
| V284 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0381; boş-dolu fraud farkı=13.153 puan |
| V285 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=-0.0064; boş-dolu fraud farkı=13.153 puan |
| V286 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0063; boş-dolu fraud farkı=13.153 puan |
| V287 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0264; boş-dolu fraud farkı=13.153 puan |
| V288 | double | false | %0.1981 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0391; boş-dolu fraud farkı=0.630 puan |
| V289 | double | false | %0.1981 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0452; boş-dolu fraud farkı=0.630 puan |
| V290 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0411; boş-dolu fraud farkı=13.153 puan |
| V293 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0619; boş-dolu fraud farkı=13.153 puan |
| V294 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0282; boş-dolu fraud farkı=13.153 puan |
| V296 | double | false | %0.1981 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0368; boş-dolu fraud farkı=0.630 puan |
| V297 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0196; boş-dolu fraud farkı=13.153 puan |
| V298 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0354; boş-dolu fraud farkı=13.153 puan |
| V299 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0300; boş-dolu fraud farkı=13.153 puan |
| V300 | double | false | %0.1981 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0266; boş-dolu fraud farkı=0.630 puan |
| V301 | double | false | %0.1981 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0351; boş-dolu fraud farkı=0.630 puan |
| V303 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.1347; boş-dolu fraud farkı=13.153 puan |
| V304 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.1363; boş-dolu fraud farkı=13.153 puan |
| V305 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=-0.0006; boş-dolu fraud farkı=13.153 puan |
| V306 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0279; boş-dolu fraud farkı=13.153 puan |
| V307 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0430; boş-dolu fraud farkı=13.153 puan |
| V308 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0560; boş-dolu fraud farkı=13.153 puan |
| V309 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0213; boş-dolu fraud farkı=13.153 puan |
| V310 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0155; boş-dolu fraud farkı=13.153 puan |
| V311 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0019; boş-dolu fraud farkı=13.153 puan |
| V312 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0417; boş-dolu fraud farkı=13.153 puan |
| V313 | double | false | %0.1981 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0424; boş-dolu fraud farkı=0.630 puan |
| V314 | double | false | %0.1981 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0412; boş-dolu fraud farkı=0.630 puan |
| V315 | double | false | %0.1981 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0498; boş-dolu fraud farkı=0.630 puan |
| V316 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0362; boş-dolu fraud farkı=13.153 puan |
| V317 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0401; boş-dolu fraud farkı=13.153 puan |
| V318 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0570; boş-dolu fraud farkı=13.153 puan |
| V319 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0027; boş-dolu fraud farkı=13.153 puan |
| V320 | double | false | %0.0025 | anonim — veri sahibi açıklamamış | Boşluk %10 altında; benzerlik elemesini geçti; etiket korelasyonu=0.0183; boş-dolu fraud farkı=13.153 puan |

## Kart kimliği

card1, card2, card3, card4, card5, card6 ve addr1 sütunları birleştirilmiştir.
Boş değerler NA ile temsil edilmiştir.

- Benzersiz kart kimliği: 43018
- Kart başına ortalama işlem: 13.7277
- En büyük kart grubu: 9900 işlem

kart_id gerçek bir kart numarası değildir. Özellikle addr1 boş olduğunda farklı kartlar aynı grupta birleşebilir.

## İşlem zamanı

2017-12-01 00:00:00 UTC + (TransactionDT - 86400) saniye.
Bu zaman bilgisi yapaydır; gerçek işlem tarihi değildir.

## Eğitim ve test ayrımı

TransactionDT ve TransactionID sırasıyla kronolojik %80 eğitim ve %20 test ayrımı yapılmıştır.

- Son eğitim TransactionDT: 12192842
- Son eğitim TransactionID: 3459431
- İlk test TransactionDT: 12192900
- İlk test TransactionID: 3459432
- Ortak işlem sayısı: 0

## Sütun seçim yöntemi

Sütun seçimi yalnızca eğitim verisiyle yapılmıştır.
382 aday sütun incelenmiştir.
Boşluk oranı %10 altında olan 86 V sütunu değerlendirilmiştir.
Aynı boşluk desenine sahip sütunlar gruplandırılmıştır.
Korelasyon eşiği 0.95 olarak kullanılmıştır.
Örneklem oranı %10, seed=42, örneklem boyutu 47179.
1454 sütun çifti incelenmiş, 9 benzer çift bulunmuştur.
Etiketle mutlak korelasyonu daha yüksek olanlara öncelik verilmiştir.
81 V sütunu tutulmuştur.

### Elenen benzer V sütunları

| Elenen | Tutulan | Korelasyon |
|---|---|---:|
| V302 | V304 | 0.969012 |
| V295 | V280 | 0.956593 |
| V292 | V294 | 0.962145 |
| V291 | V294 | 0.984272 |
| V321 | V320 | 0.956838 |

## Diğer seçim kararları

- Diğer D sütunları yüksek boşluk nedeniyle elendi.
- R_emaildomain: %75.9 boşluk nedeniyle elendi.
- dist1: %60.8 boşluk nedeniyle elendi.
- dist2: %93.2 boşluk nedeniyle elendi.
- Kimlik tablosu: %24.42 kapsam nedeniyle kullanılmadı.

## Sınırlılıklar

C, D, M ve V sütunları anonimleştirilmiştir.
Bu özelliklerin işlem anında erişilebilirliği kesin değildir.
Korelasyon analizi örnekleme dayalıdır.
Sütun seçimi henüz model performansıyla doğrulanmamıştır.
Hiçbir işlem satırı silinmemiş, boş değerler doldurulmamıştır.
