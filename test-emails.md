# Test emails

Manual test set. Send each email **from a second address** to the inbox connected to n8n.
Put the line after `Subject:` into the **Subject field** of your mail app (do not type the word "Subject").
Everything below it goes into the email body. Without a subject, Gmail joins the emails into one thread.

The emails are in different languages on purpose: the reply draft must use the client's language.

---
## 1. Lead, urgent (expected: `lead`, `high`)
Subject: Website for my bakery

Hello! My name is Anna Petrova, I own a small bakery in Yerevan.
I need a simple website with a menu and an order form.
Can you do it by next Friday? My budget is about $400.
Thanks, Anna

---
## 2. Lead in Russian (expected: `lead`, reply draft in Russian)
Subject: Нужен лендинг для курса

Здравствуйте! Я веду онлайн-курс по йоге, нужен одностраничный сайт с формой записи.
Сроки не горят, бюджет до 30 000 рублей. Сколько это будет стоить у вас?
Мария

---
## 3. Support (expected: `support`)
Subject: Contact form is broken

Hi, you made our website last year. Since yesterday the contact form does not send messages.
Please check it. — Tom, Green Garden Ltd

---
## 4. Spam (expected: `spam`)
Subject: Get 10,000 followers today!!!

Best offer! Buy 10,000 real Instagram followers for only $9.99. Click the link now, offer ends tonight!

---
## 5. Other (expected: `other`)
Subject: Invitation to a meetup

Hi team, we are organizing a design meetup on January 20. Would you like to come as guests?
Best, Lena
