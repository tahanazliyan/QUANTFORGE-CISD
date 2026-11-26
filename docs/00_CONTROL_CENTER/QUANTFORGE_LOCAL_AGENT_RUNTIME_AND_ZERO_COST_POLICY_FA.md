# QUANTFORGE — سیاست هزینه و خط‌مبنای Runtime محلی Agent

- Document ID: QF-LOCAL-AGENT-RUNTIME-001
- Version: 0.1.0
- Status: PROPOSED ARCHITECTURE / PREFLIGHT BLOCKED
- Date: 2026-11-26
- Owner: Product Owner (Taha)
- Technical architecture: Alice
- Canonical repository: `tahanazliyan/QUANTFORGE-CISD`
- Active branch at baseline capture: `assistant/direct-development`
- Baseline commit: `6c2f55eec581cc0ada493f9af048a660d0fd9bb4`

> این سند درباره زیرساخت نیروی کار مهندسی هوش مصنوعی QUANTFORGE است؛ نه درباره Runtime محصول معاملاتی، MT5 یا اجرای سفارش.

## 1. هدف و دامنه

هدف، ایجاد یک محیط اجرای محلی و قابل‌کنترل برای Agentهای مهندسی QUANTFORGE است تا بتوانند در محدوده یک Mission مشخص، ورودی مجاز را بررسی کنند، تغییرات کد را پیشنهاد دهند، تست اجرا کنند و خروجی قابل‌ممیزی شامل Patch، Evidence و Final Report تحویل دهند.

«Arena» در مدل عملیاتی QUANTFORGE نام نیروی اجرایی/نقش مأموریتی است. OpenHands در این سند صرفاً یک گزینه نرم‌افزاری برای میزبانی و اجرای محلی این نیروی کار است. این تصمیم **به معنی آن نیست** که هر سرویس Hosted یا محصول ثالثی با نام Arena قابلیت نصب محلی دارد؛ چنین قابلیتی برای سرویس‌های ثالث در این سند فرض یا تأیید نشده است.

این Runtime از معماری خود محصول معاملاتی جداست. تصمیم‌های QF-LOC-003 و QF-PROD-002 درباره عدم وابستگی محصول به Local AI/API و Local-first بودن محصول، با استفاده از یک Agent توسعه‌دهنده برای ساخت و نگهداری نرم‌افزار تعارض ندارند.

## 2. الزام هزینه‌ای مالک پروژه

- الزامات MVP: نرم‌افزارهای Free/Open Source و اجرای Self-hosted تا حد امکان.
- هیچ اشتراک پولی، Cloud Agent پولی، GitHub Pro، ChatGPT Pro، OpenHands Cloud یا API مدل پولی بدون مجوز جداگانه مالک تهیه یا فعال نشود.
- هزینه مصرف توکن از سرویس بیرونی در MVP مجاز نیست.
- استفاده از مدل محلی، در صورت عبور از آزمون کیفیت و منابع، مسیر ترجیحی برای جلوگیری از هزینه API است.
- رایگان بودن نرم‌افزار Agent به معنی رایگان بودن مدل زبانی یا سرویس Inference نیست.
- هزینه برق، استهلاک سخت‌افزار و فضای ذخیره‌سازی همچنان وجود دارد و «صفر هزینه مطلق» ادعا نمی‌شود.
- اگر مدل محلی قابل‌قبولی روی سخت‌افزار حاضر به دست نیاید، مسیر باید تا یافتن گزینه رایگان و قابل‌قبول در وضعیت BLOCKED/DEFERRED بماند؛ خرید سرویس پولی راه‌حل پیش‌فرض نیست.

## 3. گزینه اجرایی مورد ارزیابی

### 3.1 OpenHands

مخزن اصلی OpenHands با مجوز MIT منتشر شده و Agent Canvas به‌عنوان Control Center خودمیزبان معرفی می‌شود. Agent Canvas می‌تواند به Agent Server محلی یا Backendهای جداگانه متصل شود. کد متن‌باز و اجرای محلی آن نیازمند اشتراک تجاری نیست؛ استفاده از OpenHands Cloud یا Provider پولی تصمیمی جداگانه است.

مراجع رسمی:
- [OpenHands repository and license](https://github.com/OpenHands/OpenHands)
- [Agent Canvas architecture](https://docs.openhands.dev/openhands/usage/agent-canvas/architecture)
- [OpenHands self-hosting](https://github.com/OpenHands/OpenHands/blob/main/docs/SELF_HOSTING.md)
- [Software Agent SDK / Agent Server](https://github.com/OpenHands/software-agent-sdk)

### 3.2 تفکیک Canvas، Agent Server، Execution Runtime و LLM

این چهار جزء یک چیز نیستند:

1. **Agent Canvas:** رابط کنترل و مدیریت گفتگوها و Backendها.
2. **Agent Server:** سرویس مورد اعتماد میزبان که گفتگوها، Workspaceها و اجرای Agent را مدیریت می‌کند.
3. **Execution Runtime:** محیطی که فرمان‌ها و ابزارهای Agent در آن اجرا می‌شوند.
4. **LLM / Inference Provider:** مدلی که استدلال و تولید پاسخ را انجام می‌دهد؛ ممکن است محلی یا بیرونی باشد.

Self-host بودن Canvas یا Agent Server به‌تنهایی ثابت نمی‌کند که Inference نیز محلی است یا هزینه API ندارد.

### 3.3 انتخاب Runtime امن

در مستندات فعلی SDK، مقدار پیش‌فرض `OH_CONVERSATION_RUNTIME=local` است؛ در این حالت اجرای گفتگو می‌تواند مستقیماً در محیط میزبان انجام شود. این حالت برای Sandbox امن QUANTFORGE انتخاب نمی‌شود.

حالت Docker با `OH_CONVERSATION_RUNTIME=docker` برای هر Conversation یک Execution Container جدا ایجاد می‌کند. در این طرح:

- Agent Server میزبان، مؤلفه مورد اعتماد و مدیر چرخه عمر Containerها است.
- دسترسی Docker فقط در لایه Supervisor/Agent Server باقی می‌ماند.
- Docker Socket به Execution Container یا خود Agent Mount نمی‌شود.
- Agent فقط Workspace مأموریت و ورودی‌های Allowlist‌شده را می‌بیند.
- هیچ `--privileged`، Docker-in-Docker، Host Networking یا دسترسی مستقیم Agent به Docker Daemon مجاز نیست.
- Workspace ورودی در صورت امکان Read-only است؛ فقط Mission Workspace خروجی قابلیت نوشتن دارد.
- پوشه Windows User Profile، کلیدهای SSH، Credential Store، فایل‌های شخصی و سایر مخازن به Container ارائه نمی‌شوند.
- پورت‌های سرویس فقط روی Loopback میزبان Bind می‌شوند؛ Egress شبکه باید محدود و مستند باشد.

این معماری یک **نامزد طراحی** است. سازگاری کامل نسخه جاری OpenHands با Rootless Docker در WSL2، سیاست‌های Mount و محدودسازی منابع هنوز روی سیستم ما آزموده نشده است؛ بنابراین Runtime نهایی تأیید نشده است.

مراجع اجرایی:
- [Agent Server Docker Conversation Runtime](https://github.com/OpenHands/software-agent-sdk/blob/main/openhands-agent-server/openhands/agent_server/README.md)
- [Docker Rootless mode](https://docs.docker.com/engine/security/rootless/)

## 4. معماری نامزد برای میزبان فعلی

```text
Windows 10 Pro
└── WSL2
    └── Ubuntu 24.04
        └── Rootless Docker Engine (candidate)
            ├── Trusted Agent Server / Supervisor
            │   └── controls rootless Docker daemon
            └── Per-Mission / Per-Conversation Execution Container
                ├── allowlisted inputs (read-only)
                ├── mission workspace (writable)
                └── patch + tests + evidence + report
```

Agent Server/Supervisor یک مؤلفه مورد اعتماد در این مدل است و باید جدا از محیط اجرای Agent سخت‌سازی شود. حضور Docker Socket در Supervisor با حضور آن در Execution Container یکسان نیست؛ دومی ممنوع است.

Rootless Docker فقط یک لایه کاهش ریسک است و معادل VM مستقل یا مرز امنیتی کامل Hypervisor نیست. WSL2 نیز Kernel مشترک خود را برای توزیع‌های WSL دارد. در صورت عدم امکان ساخت مرز اجرای کافی با این ترکیب، باید یک محیط ایزوله‌تر و همچنان رایگان ارزیابی شود؛ کاهش کنترل امنیتی برای سازگاری پذیرفته نیست.

## 5. مدل LLM و هزینه Inference

- هنوز هیچ مدل محلی، Quantization، Provider یا API انتخاب نشده است.
- هیچ API Key پولی در MVP مجاز نیست.
- اگر Inference محلی انتخاب شود، Agent Server باید فقط به Endpoint محلی و کنترل‌شده متصل باشد.
- Cloud fallback، ارسال خودکار Prompt/Source به Provider بیرونی و فعال‌سازی مخفیانه API ممنوع است.
- کیفیت کدنویسی، Tool Calling، پایداری، سرعت و مصرف RAM/CPU باید با مجموعه Taskهای واقعی و بی‌خطر سنجیده شود.
- اگر مدل محلی ضعیف‌تر از حد پذیرش باشد، نتیجه باید صریحاً ثبت شود؛ افزایش هزینه یا کاهش معیار پذیرش مجاز نیست.

## 6. خط مبنای سخت‌افزار و سیستم — VERIFIED / BLOCKED

| مورد | مشاهده | وضعیت |
|---|---|---|
| دستگاه | Dell Precision 5510 | VERIFIED |
| CPU | Intel Core i7-6820HQ؛ 4 Cores / 8 Logical Processors | VERIFIED |
| RAM | حدود 15.82 GB | VERIFIED |
| GPU | NVIDIA Quadro M1000M با 2 GB VRAM | VERIFIED |
| OS | Windows 10 Pro x64، Build 19045 | VERIFIED |
| ESU enrollment | پیام Windows Update مبنی بر Enrollment مشاهده شده | VERIFIED؛ نوع/مدت مجوز و پشتیبانی هر نرم‌افزار جداگانه بررسی شود |
| WSL | نسخه 3.0.5.0؛ Kernel 6.18.58.1-1 | VERIFIED |
| Ubuntu | Ubuntu-24.04 ثبت‌شده به‌عنوان WSL2 | VERIFIED |
| Ubuntu running state | Stopped | VERIFIED |
| VirtualMachinePlatform | Disabled | VERIFIED |
| Hyper-V full feature | Disabled؛ برای طرح WSL2 به‌تنهایی فعال‌سازی Hyper-V کامل لازم فرض نمی‌شود | VERIFIED |
| WSL2 startup | با `HCS_E_SERVICE_NOT_AVAILABLE` و هشدار فعال نبودن Virtual Machine Platform متوقف شده | VERIFIED |
| Docker Engine/Desktop | نصب نیست / در PATH در دسترس نیست | VERIFIED |
| Linux-side prerequisites | systemd، uidmap، /etc/subuid، /etc/subgid و فضای آزاد داخل Ubuntu هنوز بررسی نشده‌اند | UNVERIFIED |
| محل VHDX توزیع Ubuntu | هنوز تعیین نشده | UNVERIFIED |

در ممیزی منابع ثبت‌شده، فضای آزاد C حدود 29.98 GB و D حدود 244.56 GB بوده است؛ محل واقعی VHDX هنوز مشخص نیست. این اعداد Snapshot ممیزی هستند، نه تضمین فضای آزاد فعلی.

### محدودیت منابع

در MVP فقط یک Agent هم‌زمان در نظر گرفته می‌شود. اجرای هم‌زمان چند Agent و مدل محلی بزرگ فعلاً هدف نیست. هر سقف CPU/RAM/Swap باید بعد از فعال‌شدن مجاز WSL2 و Benchmark اندازه‌گیری شود؛ هیچ `.wslconfig` یا محدودیت سیستمی هنوز اعمال نشده است.

## 7. وضعیت اجرایی در 2026-11-26

| مؤلفه یا اقدام | وضعیت |
|---|---|
| الزام Free/Open Source و عدم خرید سرویس پولی در MVP | OWNER REQUIREMENT / DECIDED |
| OpenHands به‌عنوان گزینه | CANDIDATE / NOT ADOPTED |
| WSL2 Ubuntu 24.04 registration | VERIFIED |
| امکان Start کردن Ubuntu | BLOCKED: VirtualMachinePlatform غیرفعال |
| VirtualMachinePlatform enablement | NOT APPROVED / NOT PERFORMED |
| Rootless Docker installation | NOT INSTALLED |
| OpenHands installation | NOT INSTALLED |
| Local LLM installation/benchmark | NOT STARTED |
| Secure Docker conversation runtime test | NOT STARTED |
| Arena M-0003 | BLOCKED / NOT_STARTED؛ موانع هویت، Fork، امنیت و Session همچنان برقرارند |

تا این نقطه هیچ Windows Feature، BIOS، BCD، WSL Distribution، Docker، GitHub permission، Secret یا Repository setting تغییر داده نشده است.

## 8. مراحل بعدی و Gateها

1. اجرای فقط ممیزی Read-only محل VHDX و ثبت فضای ذخیره‌سازی توزیع Ubuntu؛ بدون تغییر فایل یا رجیستری.
2. پس از بررسی سازگاری فنی و ارائه دستور دقیق، برای فعال‌سازی `VirtualMachinePlatform` و Restart از مالک مجوز صریح بگیر. تا قبل از آن هیچ Feature تغییر نکند.
3. پس از مجوز و Restart، WSL2، Ubuntu، systemd، uidmap، subordinate ID ranges و فضای فایل‌سیستم Linux را بررسی کن.
4. مستندات و نسخه جاری Agent Canvas/SDK را مجدداً بررسی کن؛ سازگاری Rootless Docker، Docker Conversation Runtime، محدودیت منابع و مرز اعتماد را با آزمون عملی ثابت کن.
5. ابتدا یک پروژه Synthetic و بی‌خطر را با یک Agent اجرا کن؛ هیچ Canonical Source، Credential، MT5 یا Broker به آن داده نشود.
6. خروجی پذیرش: Patch، تست‌های واقعاً اجراشده، Evidence Manifest شامل SHA-256 و Final Report؛ سپس Review مستقل.
7. تنها پس از Benchmark و Review می‌توان درباره استفاده از این Runtime به‌عنوان بستر داخلی Arena تصمیم گرفت.

## 9. اختیارات ممنوع و شرط توقف

- هیچ تغییر Windows/BIOS/BCD/WSL/Docker بدون مجوز صریح مالک انجام نشود.
- فعال‌سازی `VirtualMachinePlatform`، Restart، انتقال VHDX، نصب Docker یا نصب Agent هنوز مجاز نشده‌اند.
- Docker Socket، Host filesystem گسترده، Windows drives، secrets و GitHub write credentials به Agent داده نشوند.
- `--privileged`، host networking، force-push، self-approval، self-merge و دسترسی مستقیم به Canonical ممنوع‌اند.
- اگر Rootless Docker یا تنظیمات فعلی Agent Server نتوانند مرز امنیتی پذیرفتنی بسازند، اجرا متوقف و گزینه امن دیگری بررسی شود.
- این سند مجوز اجرای M-0003، نوشتن در Arena، تغییر Permission/Ruleset یا تغییر Branch نیست.

## 10. مرجعیت و تغییرات

این سند مرجع تصمیم‌های مربوط به هزینه، انتخاب بستر Agent محلی و پیش‌نیازهای امنیتی آن است. وضعیت زنده میزبان در Current Session Handoff ثبت می‌شود. هر تغییر در Runtime نهایی، مدل هزینه، دسترسی شبکه، Mountها، identity یا مرزهای اعتماد باید با نسخه جدید و Decision Register هماهنگ شود.

| Source | استفاده |
|---|---|
| [OpenHands](https://github.com/OpenHands/OpenHands) | کد Agent Canvas و مجوز پروژه |
| [OpenHands Agent Server](https://github.com/OpenHands/software-agent-sdk) | رفتار Agent Server و Execution Runtime |
| [Docker Rootless](https://docs.docker.com/engine/security/rootless/) | مبانی اجرای Daemon بدون Root |
| [Microsoft WSL](https://learn.microsoft.com/windows/wsl/) | پیش‌نیازها و محدودیت‌های WSL2 |
