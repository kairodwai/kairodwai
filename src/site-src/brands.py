# หน้ายี่ห้อ (SEO ขั้น 2, Moss 6 พ.ย. 69 "ลุยต่อให้จบ"): ยี่ห้อที่คนค้นขายเยอะ + ราคาต่อคันสูง
# ทุกหน้าสร้างจาก design/project/Brand.dc.html (ต้นแบบ Toyota) แล้วแทนข้อความเฉพาะยี่ห้อ
# รายชื่อรุ่น + ปี ดึงจาก CARS ตัวเดียวกับฟอร์ม (ข้อมูลเดียว ไม่พิมพ์ซ้ำ) · ไม่รับกระบะทุกรุ่น (Moss 5 พ.ย. 69)
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
_MAIN = os.path.join(os.path.dirname(HERE), 'design', 'project', 'Main.dc.html')

# slug, ชื่อในข้อมูล CARS, ชื่อที่โชว์, ชื่อไทยที่คนพิมพ์ค้น, ประโยคเปิด, คำถามเฉพาะยี่ห้อ
B = [
    dict(slug='toyota', key='Toyota', name='Toyota', th='โตโยต้า', deliv=True, page='Brand',
         more=('ขาย Yaris, Vios หรือ Corolla Cross มือสอง ที่ไหนดี', 'ส่งรูปรถ 5 รูปพร้อมรุ่นย่อย ปี และไมล์ ทางไลน์ @kairodwai หรือกรอกฟอร์มด้านบน ทีมประเมินราคาให้ ตกลงราคาแล้วทีมไปตรวจรถถึงบ้าน โอนเงินเต็มจำนวนทันทีหลังตรวจรถ ถ้ายังผ่อนอยู่ ทีมพาไปปิดยอดไฟแนนซ์ แล้วโอนส่วนต่างเข้าบัญชีคุณ ถ้าเป็นรุ่นไฮบริด เลือกรุ่นย่อยที่มีคำว่า HEV ในฟอร์ม ราคาจะต่างจากรุ่นเบนซินพอสมควร')),
    dict(slug='honda', key='Honda', name='Honda', th='ฮอนด้า', deliv=True,
         intro='City, Civic, Accord, HR-V, CR-V, Jazz และ Honda รุ่นอื่นๆ รวมรุ่นไฮบริด e:HEV รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ',
         more=('ขาย City, Civic หรือ HR-V มือสอง ที่ไหนดี', 'ส่งรูปรถ 5 รูปพร้อมรุ่นย่อย ปี และไมล์ ทางไลน์ @kairodwai หรือกรอกฟอร์มด้านบน ทีมประเมินราคาให้ ตกลงราคาแล้วทีมไปตรวจรถถึงบ้าน โอนเงินเต็มจำนวนทันทีหลังตรวจรถ ถ้ายังผ่อนอยู่ ทีมพาไปปิดยอดไฟแนนซ์ แล้วโอนส่วนต่างเข้าบัญชีคุณ ถ้าเป็นรุ่นไฮบริด เลือกรุ่นย่อยที่มีคำว่า e:HEV ในฟอร์ม ราคาจะต่างจากรุ่นเบนซินพอสมควร'),   # GEO 29 พ.ย. 69: ลีดจาก ChatGPT เข้าหน้ายี่ห้อ → ตอบคำถาม 'ขายที่ไหนดี' ให้จบในตัว
         q=('Honda ไฮบริด e:HEV รับไหม', 'รับ City, Civic, Accord, HR-V และ CR-V รุ่น e:HEV ตามรุ่นในรายการด้านบน ราคาคิดจากรุ่นย่อย ปี ไมล์ และสภาพรถจริง')),
    dict(slug='benz', key='Mercedes-Benz', name='Benz', th='เบนซ์', deliv=True,
         intro='C-Class, E-Class, GLA, GLC, CLA, S-Class และ Benz รุ่นอื่นๆ รวมรุ่นปลั๊กอินไฮบริดและ EQ ไฟฟ้า รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ',
         more=('รับซื้อรถเบนซ์ไมล์เยอะ หรือหมดประกันศูนย์แล้ว ได้ไหม', 'รับ ถ้าเป็นรถปี 2016 ขึ้นไป ไมล์ไม่เกิน 150,000 กม. หมดประกันศูนย์แล้วก็ขายได้ ถ้ามีสมุดเช็คระยะหรือใบเสร็จเปลี่ยนอะไหล่ ส่งรูปมาด้วย ทีมจะประเมินราคาได้ใกล้ความจริงขึ้น'),   # SEO 27 พ.ย. 69: คำ "รับซื้อรถเบนซ์" อันดับ 25
         q=('Benz ปลั๊กอินไฮบริด อย่าง C 350 e, E 300 e รับไหม', 'รับ ทั้งรุ่นปลั๊กอินไฮบริด (รุ่นที่ลงท้ายด้วย e) และรุ่น EQ ไฟฟ้า ตามรุ่นในรายการด้านบน')),
    dict(slug='bmw', key='BMW', name='BMW', th='บีเอ็มดับเบิลยู', deliv=True,
         intro='Series 3, Series 5, X1, X3, X5, i4, iX และ BMW รุ่นอื่นๆ รวมรุ่นปลั๊กอินไฮบริดอย่าง 330e และ 530e รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ',
         more=('ขาย BMW Series 3 หรือ X1 มือสอง ที่ไหนดี', 'ส่งรูปรถ 5 รูปพร้อมรุ่นย่อย ปี และไมล์ ทางไลน์ @kairodwai หรือกรอกฟอร์มด้านบน ทีมประเมินราคาให้ ตกลงราคาแล้วทีมไปตรวจรถถึงบ้าน โอนเงินเต็มจำนวนทันทีหลังตรวจรถ ถ้ายังผ่อนอยู่ ทีมพาไปปิดยอดไฟแนนซ์ แล้วโอนส่วนต่างเข้าบัญชีคุณ ถ้ามีประวัติเข้าศูนย์ BMW หรือใบเสร็จเช็คระยะ ถ่ายรูปส่งมาด้วย ประวัติครบช่วยให้ประเมินราคาได้ใกล้ความจริง'),   # GEO 29 พ.ย. 69: ลีดจาก ChatGPT เข้าหน้ายี่ห้อ → ตอบคำถาม 'ขายที่ไหนดี' ให้จบในตัว
         q=('BMW 330e หรือ 530e รับไหม', 'รับ ทั้ง 330e, 530e และ BMW ไฟฟ้าอย่าง i4, iX ตามรุ่นในรายการด้านบน')),
    dict(slug='mg', key='MG', name='MG', th='เอ็มจี',
         intro='MG ZS, MG5, HS, MG4 Electric, ZS EV และ MG รุ่นอื่นๆ รวมรถไฟฟ้า รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ',
         more=('ขาย MG ZS, MG5 หรือ MG4 มือสอง ที่ไหนดี', 'ส่งรูปรถ 5 รูปพร้อมรุ่นย่อย ปี และไมล์ ทางไลน์ @kairodwai หรือกรอกฟอร์มด้านบน ทีมประเมินราคาให้ ตกลงราคาแล้วทีมไปตรวจรถถึงบ้าน โอนเงินเต็มจำนวนทันทีหลังตรวจรถ ถ้ายังผ่อนอยู่ ทีมพาไปปิดยอดไฟแนนซ์ แล้วโอนส่วนต่างเข้าบัญชีคุณ ถ้าเป็นรถไฟฟ้า ถ่ายรูปหน้าจอที่โชว์เปอร์เซ็นต์แบตเตอรี่และระยะวิ่งที่เหลือส่งมาด้วย'),   # GEO 29 พ.ย. 69: ลีดจาก ChatGPT เข้าหน้ายี่ห้อ → ตอบคำถาม 'ขายที่ไหนดี' ให้จบในตัว
         q=('MG ไฟฟ้า อย่าง MG4, ZS EV รับไหม', 'รับ ทั้ง MG4 Electric, ZS EV, ES และ S5 EV ตามรุ่นในรายการด้านบน ราคาคิดจากรุ่นย่อย ปี ไมล์ และสภาพรถจริง')),
    dict(slug='porsche', key='Porsche', name='Porsche', th='ปอร์เช่',
         intro='Cayenne, Macan, Panamera, 911, Taycan, 718 และ Porsche รุ่นอื่นๆ รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ',
         more=('ขาย Porsche Cayenne หรือ Macan มือสอง ที่ไหนดี', 'ส่งรูปรถ 5 รูปพร้อมรุ่นย่อย ปี และไมล์ ทางไลน์ @kairodwai หรือกรอกฟอร์มด้านบน ทีมประเมินราคาให้ ตกลงราคาแล้วทีมไปตรวจรถถึงบ้าน โอนเงินเต็มจำนวนทันทีหลังตรวจรถ ถ้ายังผ่อนอยู่ ทีมพาไปปิดยอดไฟแนนซ์ แล้วโอนส่วนต่างเข้าบัญชีคุณ บอกออปชันสำคัญที่ติดรถมาด้วย เช่น ล้อ เบาะ หรือแพ็กเกจตกแต่ง เพราะมีผลกับราคามาก'),   # GEO 29 พ.ย. 69: ลีดจาก ChatGPT เข้าหน้ายี่ห้อ → ตอบคำถาม 'ขายที่ไหนดี' ให้จบในตัว
         q=('Porsche Taycan หรือ Macan Electric รับไหม', 'รับ ทั้ง Taycan และ Macan Electric ตามปีในรายการด้านบน')),
    dict(slug='mazda', key='Mazda', name='Mazda', th='มาสด้า', deliv=True,
         intro='Mazda2, Mazda3, CX-3, CX-30, CX-5, CX-8 และ Mazda รุ่นอื่นๆ รวมรุ่นไฟฟ้า Mazda 6e และ CX-6e รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ',
         more=('ขาย Mazda2, Mazda3 หรือ CX-5 มือสอง ที่ไหนดี', 'ส่งรูปรถ 5 รูปพร้อมรุ่นย่อย ปี และไมล์ ทางไลน์ @kairodwai หรือกรอกฟอร์มด้านบน ทีมประเมินราคาให้ ตกลงราคาแล้วทีมไปตรวจรถถึงบ้าน โอนเงินเต็มจำนวนทันทีหลังตรวจรถ ถ้ายังผ่อนอยู่ ทีมพาไปปิดยอดไฟแนนซ์ แล้วโอนส่วนต่างเข้าบัญชีคุณ เลือกรุ่นย่อยให้ตรงว่าเป็นเครื่องเบนซินหรือดีเซล (รุ่นที่มี XD) ราคาสองแบบนี้ต่างกัน รุ่นย่อยและข้อมูลเฉพาะรุ่นอยู่ที่ <a href="/mazda/mazda2/" style="color: #141414;">รับซื้อ Mazda2 มือสอง</a>'),   # GEO 29 พ.ย. 69: ลีดจาก ChatGPT เข้าหน้ายี่ห้อ → ตอบคำถาม 'ขายที่ไหนดี' ให้จบในตัว
         q=('Mazda BT-50 รับไหม', 'ไม่รับ BT-50 และรถกระบะทุกรุ่น รับเฉพาะรุ่นในรายการด้านบน')),
    dict(slug='nissan', key='Nissan', name='Nissan', th='นิสสัน',
         intro='Almera, Kicks e-POWER, X-Trail, Terra, Note, Sylphy และ Nissan รุ่นอื่นๆ รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ',
         more=('ขาย Almera, Kicks หรือ X-Trail มือสอง ที่ไหนดี', 'ส่งรูปรถ 5 รูปพร้อมรุ่นย่อย ปี และไมล์ ทางไลน์ @kairodwai หรือกรอกฟอร์มด้านบน ทีมประเมินราคาให้ ตกลงราคาแล้วทีมไปตรวจรถถึงบ้าน โอนเงินเต็มจำนวนทันทีหลังตรวจรถ ถ้ายังผ่อนอยู่ ทีมพาไปปิดยอดไฟแนนซ์ แล้วโอนส่วนต่างเข้าบัญชีคุณ ถ้าเป็นรุ่น e-POWER เลือกรุ่นย่อยนั้นในฟอร์ม ราคาจะต่างจากรุ่นเครื่องยนต์ธรรมดา'),   # GEO 29 พ.ย. 69: ลีดจาก ChatGPT เข้าหน้ายี่ห้อ → ตอบคำถาม 'ขายที่ไหนดี' ให้จบในตัว
         q=('Nissan Navara รับไหม', 'ไม่รับ Navara และรถกระบะทุกรุ่น ส่วน Terra ที่เป็นรถอเนกประสงค์ 7 ที่นั่ง รับตามปีในรายการด้านบน')),
    dict(slug='hyundai', key='Hyundai', name='Hyundai', th='ฮุนได',
         intro='Staria, H-1 และ Grand Starex รถตู้ที่จดทะเบียนเป็นรถส่วนบุคคล (ป้ายขาว) รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ',
         more=('ขาย Hyundai H-1 หรือ Staria มือสอง ที่ไหนดี', 'ส่งรูปรถ 5 รูปพร้อมรุ่นย่อย ปี และไมล์ ทางไลน์ @kairodwai หรือกรอกฟอร์มด้านบน ทีมประเมินราคาให้ ตกลงราคาแล้วทีมไปตรวจรถถึงบ้าน โอนเงินเต็มจำนวนทันทีหลังตรวจรถ ถ้ายังผ่อนอยู่ ทีมพาไปปิดยอดไฟแนนซ์ แล้วโอนส่วนต่างเข้าบัญชีคุณ รับเฉพาะรถตู้ป้ายขาว บอกจำนวนที่นั่งและถ่ายรูปห้องโดยสารด้านหลังมาด้วย'),   # GEO 29 พ.ย. 69: ลีดจาก ChatGPT เข้าหน้ายี่ห้อ → ตอบคำถาม 'ขายที่ไหนดี' ให้จบในตัว
         q=('Hyundai รุ่นอื่น อย่าง Creta หรือ Ioniq 5 รับไหม', 'ตอนนี้รับเฉพาะรถตู้ Staria, H-1 และ Grand Starex ที่เป็นป้ายขาว ไม่รับรถตู้ป้ายเหลืองหรือรถสาธารณะ')),
    dict(slug='audi', key='Audi', name='Audi', th='อาวดี้',
         intro='A3, A4, A5, A6, Q3, Q5, Q7 และ Audi รุ่นอื่นๆ รวมรุ่นไฟฟ้า e-tron GT และ Q8 e-tron รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ',
         more=('Audi ตระกูล S และ RS ก็รับ', 'รุ่นสมรรถนะสูงอย่าง S3 Sportback, RS 3 Sportback, RS 4 Avant, RS 6 Avant, RS 7 Sportback, RS Q3 Sportback, RS Q8 และ RS e-tron GT อยู่ในรายการรุ่นย่อยของเรา เลือกได้ในฟอร์มด้านบน'),
         q=('Audi ไฟฟ้า e-tron รับไหม', 'รับ ทั้ง e-tron GT และ Q8 e-tron รวมรุ่นปลั๊กอินไฮบริด TFSI e ตามรุ่นในรายการด้านบน')),
    dict(slug='byd', key='BYD', name='BYD', th='บีวายดี',
         intro='Atto 3, Dolphin, Seal, Sealion 6 DM-i, Sealion 7, M6 และ BYD รุ่นอื่นๆ ทั้งรถไฟฟ้าและปลั๊กอินไฮบริด DM-i รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ',
         more=('ขาย BYD Atto 3, Dolphin หรือ Seal มือสอง ที่ไหนดี', 'ส่งรูปรถ 5 รูปพร้อมรุ่นย่อย ปี และไมล์ ทางไลน์ @kairodwai หรือกรอกฟอร์มด้านบน ทีมประเมินราคาให้ ตกลงราคาแล้วทีมไปตรวจรถถึงบ้าน โอนเงินเต็มจำนวนทันทีหลังตรวจรถ ถ้ายังผ่อนอยู่ ทีมพาไปปิดยอดไฟแนนซ์ แล้วโอนส่วนต่างเข้าบัญชีคุณ ถ่ายรูปหน้าจอที่โชว์เปอร์เซ็นต์แบตเตอรี่และระยะวิ่งที่เหลือส่งมาด้วย ช่วยให้ประเมินราคารถไฟฟ้าได้แม่นขึ้น สายชาร์จที่แถมมากับรถก็หยิบมาวางถ่ายรวมไว้ด้วย ถ้าหายหรือเคยเปลี่ยน บอกมาตั้งแต่แรก'),   # GEO 29 พ.ย. 69: ลีดจาก ChatGPT เข้าหน้ายี่ห้อ → ตอบคำถาม 'ขายที่ไหนดี' ให้จบในตัว
         q=('BYD ปลั๊กอินไฮบริด DM-i รับไหม', 'รับ ทั้ง Seal 5 DM-i, Sealion 5 DM-i และ Sealion 6 DM-i รวมรถไฟฟ้าทุกรุ่นในรายการด้านบน')),
    dict(slug='lexus', key='Lexus', name='Lexus', th='เล็กซัส',
         intro='ES, NX, RX, UX, LM, LX, IS และ Lexus รุ่นอื่นๆ รวมรุ่นไฮบริดและรถไฟฟ้า RZ รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ',
         more=('Lexus ไฮบริดรุ่นที่ลงท้ายด้วย h', 'ES 300h, IS 300h, GS 300h, NX 300h, RX 350h, RX 450h, UX 250h, LS 500h, LM 300h และ LM 350h อยู่ในรายการของเรา ราคาคิดจากรุ่นย่อย ปี ไมล์ และสภาพแบตเตอรี่กับตัวรถจริง'),
         q=('Lexus LM รับไหม', 'รับ LM ที่จดทะเบียนเป็นรถส่วนบุคคล (ป้ายขาว) ตามปีในรายการด้านบน ไม่รับรถป้ายเหลืองหรือรถเช่า')),
    dict(slug='mitsubishi', key='Mitsubishi', name='Mitsubishi', th='มิตซูบิชิ',
         intro='Pajero Sport, Xpander, Xforce, Outlander, Attrage, Mirage และ Mitsubishi รุ่นอื่นๆ รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ',
         more=('ขาย Xpander หรือ Pajero Sport มือสอง ที่ไหนดี', 'ส่งรูปรถ 5 รูปพร้อมรุ่นย่อย ปี และไมล์ ทางไลน์ @kairodwai หรือกรอกฟอร์มด้านบน ทีมประเมินราคาให้ ตกลงราคาแล้วทีมไปตรวจรถถึงบ้าน โอนเงินเต็มจำนวนทันทีหลังตรวจรถ ถ้ายังผ่อนอยู่ ทีมพาไปปิดยอดไฟแนนซ์ แล้วโอนส่วนต่างเข้าบัญชีคุณ ถ้าเป็นรุ่นท็อปหรือมีของแต่งจากศูนย์ บอกมาด้วย ทีมจะคิดราคาตามรุ่นย่อยจริง'),   # GEO 29 พ.ย. 69: ลีดจาก ChatGPT เข้าหน้ายี่ห้อ → ตอบคำถาม 'ขายที่ไหนดี' ให้จบในตัว
         q=('Mitsubishi Triton รับไหม', 'ไม่รับ Triton และรถกระบะทุกรุ่น ส่วน Pajero Sport ที่เป็นรถอเนกประสงค์ 7 ที่นั่ง รับตามปีในรายการด้านบน')),
]

# ข้อมูลจริงจากคำขอขายในฟอร์มเว็บ 3 พ.ย.–26 ธ.ค. 2569 (194 คัน ตัดข้อมูลซ้ำแล้ว) นับรวมเท่านั้น ไม่มีข้อมูลลูกค้า · 26 ธ.ค. 69 ติ๊ดสั่งดันยี่ห้อที่ยังไม่ติดหน้าแรก
OWN = {
    'toyota': [('คนขาย Toyota ส่งรุ่นไหนมาให้ตีราคามากสุด', 'ช่วง 3 พฤศจิกายน ถึง 26 ธันวาคม 2569 มี Toyota ส่งเข้ามา 40 คัน มากกว่าทุกยี่ห้อ อันดับแรกคือ Fortuner 7 คัน ตามด้วย Yaris, Yaris Ativ และ Corolla Cross อย่างละ 6 คัน เลขไมล์ตรงกลางอยู่ที่ 90,000 กม. และ 12 คันยังผ่อนอยู่'),
               ('Yaris กับ Yaris Ativ ทำไมต้องบอกให้ชัด', 'สองรุ่นนี้ชื่อใกล้กันแต่ตัวถังต่างกัน Yaris เป็นห้าประตู Ativ เป็นสี่ประตู เจ้าของหลายคนพิมพ์มาแค่ Yaris ทีมเลยต้องถามกลับ ถ่ายท้ายรถมารูปเดียวก็จบ ส่วน Fortuner ให้บอกด้วยว่าเป็น Legender หรือรุ่นธรรมดา ขับสองหรือขับสี่')],
    'honda': [('Honda ที่ส่งมาให้เราตีราคา เกินหนึ่งในสามเป็น HR-V', 'จาก Honda 28 คันที่เจ้าของกรอกเข้ามาระหว่าง 3 พฤศจิกายน ถึง 26 ธันวาคม 2569 เป็น HR-V 10 คัน City 6 คัน Jazz กับ Civic รุ่นละ 4 คัน ที่เหลือคือ Accord และ CR-V ในจำนวนนี้ 12 คันยังติดไฟแนนซ์ ใครยังผ่อนอยู่ อ่านวิธีขอยอดปิดได้ที่ <a href="/finance/" style="color: #141414;">ขายรถติดไฟแนนซ์</a>'),
              ('HR-V เครื่อง 1.8 กับ e:HEV ส่งข้อมูลต่างกันยังไง', 'HR-V 1.8 ดูที่ปี รุ่นย่อย และประวัติเปลี่ยนน้ำมันเกียร์ ส่วน e:HEV เป็นไฮบริด ให้แนบใบตรวจระบบไฮบริดจากศูนย์ครั้งล่าสุดถ้ามี City 1.0 Turbo บอกให้ครบว่าเป็น S, V, SV หรือ RS เพราะราคาตั้งต้นไม่เท่ากัน')],
    'benz': [('Benz ที่เจ้าของส่งมาขาย เป็นรุ่นไหนบ้าง', 'นับจากฟอร์มในเว็บ 3 พฤศจิกายน ถึง 26 ธันวาคม 2569 ได้ 19 คัน เป็น C-Class กับ CLA รุ่นละ 4 คัน GLA 3 คัน ที่เหลือกระจายไปที่ E-Class, CLS, A-Class, GLB, GLC และ GLE มีปลั๊กอินไฮบริด 5 คัน และผ่อนหมดแล้ว 16 คัน'),
             ('Benz ปลั๊กอินไฮบริด ต้องเตรียมอะไรเพิ่ม', 'รหัสที่ลงท้ายด้วย e อย่าง C350e หรือ GLC350e ให้ถ่ายหน้าจอที่บอกระยะวิ่งด้วยไฟฟ้าตอนชาร์จเต็ม สายชาร์จที่มากับรถ และประวัติแบตเตอรี่จากศูนย์ถ้าเคยตรวจ ของสามอย่างนี้ทำให้ทีมตีราคาได้โดยไม่ต้องเผื่อเรื่องแบต')],
    'bmw': [('BMW ที่ส่งมาตีราคา เกือบครึ่งเป็น Series 3', 'เจ้าของ BMW กรอกฟอร์มเข้ามา 16 คัน ในช่วง 3 พฤศจิกายน ถึง 26 ธันวาคม 2569 แบ่งเป็น Series 3 จำนวน 7 คัน X1 และ Series 5 รุ่นละ 3 คัน X3 สองคัน และ X5 หนึ่งคัน รุ่นที่เจอซ้ำบ่อยสุดคือ 330e M Sport ค่ากลางเลขไมล์อยู่ราว 85,000 กม.'),
            ('BSI ยังเหลือหรือหมดแล้ว บอกไว้ก่อนได้เปรียบ', 'ถ้าแพ็กเกจบำรุงรักษา BSI ยังไม่หมด ถ่ายหน้าที่บอกวันหมดอายุหรือเลขไมล์ที่ครอบคลุมส่งมาพร้อมรูปรถ ถ้าหมดแล้วและไปซ่อมอู่นอก แนบใบเสร็จงานใหญ่ที่เคยทำ รถที่เห็นประวัติตั้งแต่แรก ทีมไม่ต้องหักเผื่อสิ่งที่มองไม่เห็น')],
    'mitsubishi': [('Mitsubishi ที่ส่งมา ครึ่งหนึ่งคือ Pajero Sport', 'ไม่นับกระบะซึ่งเราไม่รับ มี Mitsubishi เข้ามา 8 คันในช่วง 3 พฤศจิกายน ถึง 26 ธันวาคม 2569 คือ Pajero Sport 4 คัน Xpander 2 คัน Mirage กับ Attrage อย่างละคัน เลขไมล์มีตั้งแต่ 40,000 ถึง 140,000 กม.'),
                   ('Pajero Sport กับ Xpander ทีมจะถามอะไร', 'Pajero Sport ถามว่าขับสองหรือขับสี่ ชื่อรุ่นย่อยท้ายรถ และเคยลากหรือลุยน้ำไหม ส่วน Xpander ถามว่าเป็นรุ่นธรรมดาหรือ Cross และเคยใช้รับจ้างหรือเปล่า ตอบตรงตั้งแต่แรก ราคาที่ตกลงกันจะไม่ต้องคุยใหม่ตอนเจอรถ')],
    'hyundai': [('ขายรถตู้ Hyundai ถ่ายรูปอะไรมาบ้าง', 'H-1 กับ Staria ดูแค่ภายนอกไม่พอ ถ่ายห้องโดยสารให้เห็นเบาะทุกแถว เปิดประตูสไลด์ทั้งสองข้าง แอร์หลัง และจอหรือเครื่องเสียงที่ติดเพิ่ม ถ้าเคยเปลี่ยนเบาะเป็น VIP บอกด้วยว่าเบาะเดิมยังอยู่ไหม'),
                ('รถตู้ใช้งานบริษัทหรือรับส่งพนักงาน ขายได้ไหม', 'ถ้าเป็นป้ายทะเบียนส่วนบุคคล ปีและไมล์อยู่ในเกณฑ์ ขายได้ รถในนามบริษัทต้องมีหนังสือรับรองและผู้มีอำนาจเซ็น อ่านขั้นตอนที่ <a href="/guide/sell-company-car/" style="color: #141414;">ขายรถบริษัท</a> ส่วนป้ายเขียวหรือป้ายฟ้าเราไม่รับ')],
    'porsche': [('ขาย Porsche ส่งข้อมูลอะไร ถึงจะได้ราคาที่ตรง', 'Porsche รุ่นเดียวกันปีเดียวกันราคาห่างกันได้มากเพราะออปชัน ส่งรายการออปชันตอนซื้อหรือรูปสติกเกอร์ข้อมูลรถมาด้วย ตามด้วยสมุดเข้าศูนย์ จำนวนกุญแจ และบอกว่าเป็นรถศูนย์ไทยหรือรถนำเข้าอิสระ'),
                ('Porsche แต่งมา เปลี่ยนล้อหรือท่อ ขายได้ไหม', 'ขายได้ บอกว่าเปลี่ยนอะไรไปและของเดิมยังเก็บไว้หรือเปล่า ของเดิมครบช่วยได้มาก รถแต่งที่ต้องแจ้งขนส่งก่อนโอน อ่านต่อที่ <a href="/guide/sell-modified-car/" style="color: #141414;">ขายรถแต่ง</a>')],
}
BY = {d['slug']: d for d in B}
BY_KEY = {d['key']: d for d in B}


def _cars():
    s = open(_MAIN, encoding='utf-8').read()
    i = s.index('var CARS = '); j = s.index('// END CARS')
    return json.loads(s[i + 11:j].strip().rstrip(';'))


def models(key):
    out = []
    for m, trims in _cars()[key].items():
        ys = [y for v in trims.values() for y in v]
        a, b = max(2016, min(ys)), max(ys)
        out.append((m, f'ปี {a}' if a == b else f'ปี {a}–{b}'))
    return sorted(out, key=lambda x: x[0].lower())


GREEN = re.compile(r'e:HEV|\bHEV\b|Hybrid|PHEV|\bEV\b|Electric|electric|e-POWER|e-Power|\d{3} ?e\b|\be\b|^EQ|^i\d|^iX|Taycan|Leaf|Ioniq|e:N|bZ|6e$|S5 EV|Cyberster|^IM\d')


DIESEL = re.compile(r'\bXD|\b\d{3}d\b|\b\d{3} d\b|[A-Z] \d{3} d\b|Diesel|diesel|CRDi|dCi|\b2\.2 ?D\b|VGS')


def facts(key):   # ข้อมูลเฉพาะยี่ห้อ ดึงจากรายชื่อรุ่นจริงของฟอร์ม (ไม่ใช่ข้อความแม่แบบ): รุ่นไฮบริด/ไฟฟ้า + รุ่นที่เลิกขายรถใหม่แล้ว
    cars = _cars()[key]
    green, old, diesel = [], [], []
    for m, trims in cars.items():
        ys = [y for v in trims.values() for y in v]
        g = sorted({t for t in trims if t and GREEN.search(t)})
        if GREEN.search(m): green.append(m)
        elif g: green.append(f'{m} ({", ".join(g[:3])}{" ฯลฯ" if len(g) > 3 else ""})')
        dz = sorted({t for t in trims if t and DIESEL.search(t)})
        if dz: diesel.append(f'{m} ({", ".join(dz[:2])}{" ฯลฯ" if len(dz) > 2 else ""})')
        if max(ys) <= 2024: old.append(f'{m} (ถึงปี {max(ys)})')
    ntrim = sum(len([t for t in v if t]) for v in cars.values())
    return sorted(green, key=str.lower), sorted(old, key=str.lower), ntrim, sorted(diesel, key=str.lower)


def pages():
    out = {}
    for d in B:
        if d['slug'] == 'toyota': continue
        n, th = d['name'], d['th']
        top = d['intro'].split(' และ ')[0]
        out['Brand@' + d['slug']] = (f'/{d["slug"]}/', f'รับซื้อรถ {d["key"]} มือสอง ({th}) ให้ราคาสูง | ขายรถไว',
                                     f'รับซื้อรถ {d["key"]} ({th}) มือสองทุกรุ่น {top} ถึงหน้าบ้าน ประเมินราคาไว รับรถติดไฟแนนซ์ จ่ายเงินทันที')
    return out


def _facts_block(body, d):
    green, old, ntrim, diesel = facts(d['key'])
    n = d['name']
    H3 = '<h3 style="margin: 8px 0 0; font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: 20px; line-height: 1.35;">{}</h3>'
    P = '<p style="margin: 0; font-size: 16px; line-height: 1.7; color: #3D3B37; max-width: 760px;">{}</p>'
    add = P.format(f'ในรายการของเรามี {n} ทั้งหมด {ntrim} รุ่นย่อย ตั้งแต่ปี 2016 เลือกรุ่นย่อยได้ในฟอร์มด้านบน ราคาที่ได้คิดจากรุ่นย่อยจริง ไม่ใช่ราคากลางของรุ่น')
    cars = _cars()[d['key']]   # สรุปเฉพาะยี่ห้อจากข้อมูลรุ่นจริง (กันหน้าซ้ำแม่แบบ, 11 พ.ย. 69)
    cnt = sorted(((len([t for t in v if t]), m) for m, v in cars.items()), reverse=True)
    top = [f'{m} ({c} รุ่นย่อย)' for c, m in cnt[:3] if c]
    newest = sorted(m for m, v in cars.items() if min(y for ys in v.values() for y in ys) >= 2024)
    yrs = [y for v in cars.values() for ys in v.values() for y in ys]
    txt = f'{n} ในรายการของเรามีตั้งแต่ปี {max(2016, min(yrs))} ถึงปี {max(yrs)}'
    if top: txt += f' รุ่นที่มีรุ่นย่อยให้เลือกมากที่สุดคือ {", ".join(top)}'
    if newest: txt += f' ส่วนรุ่นที่เพิ่งเข้ามาขายตั้งแต่ปี 2024 ได้แก่ {", ".join(newest)}'
    add += H3.format(f'{n} รุ่นไหนมีรุ่นย่อยเยอะ') + P.format(txt + ' เลือกให้ตรงรุ่นย่อยในฟอร์ม ราคาที่ประเมินจะใกล้ความจริงที่สุด')
    if d.get('more'):
        add += H3.format(d['more'][0]) + P.format(d['more'][1])
    if d.get('deliv'):   # SEO 21 ธ.ค. 69: คำ "รับซื้อรถ <ยี่ห้อ>" — สรุปจากรูปส่งมอบจริง (data/portfolio.json) ลิงก์หน้าจังหวัด
        import portfolio, collections
        got = [c for c in portfolio.CARS if c.get('bslug') == d['slug']]
        if len(got) >= 3:
            short = lambda m: (d['key'] + m) if m.isdigit() else m   # "Mazda 2" → "Mazda2"
            mods = collections.Counter('Corolla Cross' if 'Corolla Cross' in c['model'] else short(c['model'].replace(d['key'] + ' ', '').split(' ')[0]) for c in got)
            provs = []
            for c in got:
                if c.get('pslug') and (c['prov'], c['pslug']) not in provs: provs.append((c['prov'], c['pslug']))
            ptxt = ' '.join(f'<a href="/{s}/" style="color: #141414;">{pv}</a>' for pv, s in provs)
            mtxt = ' '.join(f'{m} {k} คัน' for m, k in mods.most_common())
            add += H3.format(f'{n} ที่ทีมรับซื้อไปแล้ว') + P.format(f'จากรูปส่งมอบรถที่ลงไว้ในหน้าผลงาน ทีมรับซื้อ {n} ไปแล้ว {len(got)} คัน ได้แก่ {mtxt} จากหลายจังหวัด เช่น {ptxt} ดูรูปจริงได้ที่ <a href="/portfolio/" style="color: #141414;">ผลงานรับซื้อ</a>')
    for h, t in OWN.get(d['slug'], []):
        add += H3.format(h) + P.format(t)
    if green:
        add += H3.format(f'{n} ไฮบริดและไฟฟ้าที่รับซื้อ') + P.format(', '.join(green))
    if diesel:
        add += H3.format(f'{n} ดีเซลที่รับซื้อ') + P.format(', '.join(diesel))
    if old:
        add += H3.format('รุ่นที่ไม่มีขายรถใหม่แล้ว ก็ยังรับ') + P.format(', '.join(old) + ' ขอแค่ปี 2016 ขึ้นไป ไมล์ไม่เกิน 150,000 กม.')
    i = body.index('รุ่นที่รับซื้อ</h2>')
    a = body.index('</ul>', i) + len('</ul>')
    return body[:a] + add + body[a:]


def transform(body, slug):
    d = BY[slug]
    def rep(a, b, n=1):
        nonlocal body
        assert body.count(a) == n, (slug, a[:60], body.count(a))
        body = body.replace(a, b)
    # breadcrumb: "รับซื้อรถทุกยี่ห้อ" เดิมลิงก์ไป Province.dc.html (= หน้าเชียงใหม่) -> ตัดออก
    rep('<a href="Province.dc.html" style="color: #55534E;">รับซื้อรถทุกยี่ห้อ</a><span aria-hidden="true" style="color: #A8A49B;">›</span><span aria-current="page" style="color: #141414;">Toyota</span>',
        f'<span aria-current="page" style="color: #141414;">รับซื้อรถ {d["name"]}</span>')
    # ยี่ห้ออื่นที่รับซื้อ: เดิมทุกอันลิงก์กลับหน้า Toyota -> ยี่ห้อที่มีหน้าลิงก์จริง ที่เหลือเป็นป้ายเฉยๆ
    i = body.index('>ยี่ห้ออื่นที่รับซื้อ</h2>')
    a = body.index('<div style="display: flex; flex-wrap: wrap; gap: 8px;">', i); b = body.index('</div>', a)
    chips = re.findall(r'<a href="Brand\.dc\.html" (style="[^"]*")>([^<]+)</a>', body[a:b])
    st = chips[0][0]
    span_st = st.replace('text-decoration: none;', '').replace('  ', ' ')
    def chip(nm):
        x = BY_KEY.get(nm)
        return f'<a href="/{x["slug"]}/" {st}>{nm}</a>' if x else f'<span {span_st}>{nm}</span>'
    linked = [x['key'] for x in B if x['key'] != d['key']]
    rest = [nm for _, nm in chips if nm not in linked and nm != d['key']]
    body = body[:a] + '<div style="display: flex; flex-wrap: wrap; gap: 8px;">' + ''.join(chip(nm) for nm in linked + rest) + body[b:]
    k = 'ประเมินราคา Toyota ของคุณ ฟรี'   # กัน "ฟรี" ตกบรรทัดเดี่ยวบนมือถือ
    rep(k, 'ประเมินราคา Toyota <span style="white-space: nowrap;">ของคุณ ฟรี</span>')
    body = _facts_block(body, d)
    if slug == 'toyota':
        return body
    n = d['name']
    rep('<span style="white-space: nowrap;">รับซื้อรถ Toyota</span><br>', f'<span style="white-space: nowrap;">รับซื้อรถ {n}</span><br>')
    rep('Yaris, Vios, Corolla Altis, Camry, Fortuner, Corolla Cross และ Toyota รุ่นอื่นๆ รับทั้งรถติดไฟแนนซ์ ทีมไปดูรถถึงบ้านคุณ', d['intro'])
    rep('ประเมินราคา Toyota <span', f'ประเมินราคา {n} <span')
    ms = models(d['key'])
    rep('>Toyota รุ่นที่รับซื้อ</h2>', f'>{n} รุ่นที่รับซื้อ</h2>')
    rep('>25 รุ่น ตามปีที่ขายในไทย ไม่รับรถกระบะ</p>', f'>{len(ms)} รุ่น ตามปีที่ขายในไทย ปี 2016 ขึ้นไป</p>')
    i = body.index(f'>{n} รุ่นที่รับซื้อ</h2>')
    a = body.index('<ul', i); b = body.index('</ul>', a)
    li = re.search(r'<li style="background: #FFFFFF;[^>]*>', body[a:b]).group(0)
    s1, s2 = re.search(r'<li style="background: #FFFFFF;[^>]*>(<span[^>]*>)[^<]*</span>(<span[^>]*>)', body[a:b]).groups()
    body = body[:a] + body[a:body.index('>', a) + 1] + ''.join(f'{li}{s1}{m}</span>{s2}{y}</span></li>' for m, y in ms) + body[b:]
    rep('>คำถามเรื่องขาย Toyota</h2>', f'>คำถามเรื่องขาย {n}</h2>')
    rep('Toyota ยังผ่อนไม่หมด ขายได้ไหม', f'{n} ยังผ่อนไม่หมด ขายได้ไหม')
    rep('Fortuner หรือ Toyota อเนกประสงค์ รับไหม', d['q'][0])
    rep('รับ Fortuner และ Toyota ทุกรุ่นในรายการด้านบน ยกเว้นรถกระบะ', d['q'][1])
    body = body.replace('Toyota ที่รับซื้อล่าสุด', f'{n} ที่รับซื้อล่าสุด').replace('Toyota [รุ่น', f'{n} [รุ่น')   # ส่วน placeholder นี้ patches ตัดทิ้งอยู่แล้ว
    rep('>ขาย Toyota อยากรู้ราคา</h2>', f'>ขาย {n} อยากรู้ราคา</h2>')
    i = body.index('>ยี่ห้ออื่นที่รับซื้อ</h2>'); j = body.index('</div>', i)
    assert 'Toyota' not in body[:i] + body[j:], (slug, 'leftover Toyota')
    return body
