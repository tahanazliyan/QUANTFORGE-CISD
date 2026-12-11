# QUANTFORGE — سیاست هزینه و خط‌مبنای Runtime محلی Agent

> HISTORICAL NOTICE (2026-11-28): The Product Owner retired the local OpenHands / WSL / Docker / local-LLM execution path and selected Arena Workspace ZIP exchange. This document is retained only as historical research. Do not follow its installation or host-modification instructions. No local Agent runtime is selected or authorized.


- Document ID: QF-LOCAL-AGENT-RUNTIME-001
- Version: 0.2.2
- Status: HISTORICAL / SUPERSEDED / NOT ACTIVE OR APPROVED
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

### 3.3 مدل اجرای Docker Conversation

مستندات فعلی OpenHands Agent Server دو حالت را تعریف می‌کنند: local (اجرای in-process و پیش‌فرض) و docker (اجرای ایزوله برای هر Conversation). حالت docker از طریق OH_CONVERSATION_RUNTIME=docker فعال می‌شود و Agent Server بیرونی، Container مستقل هر Conversation را ایجاد و مدیریت می‌کند.

در نامزد QUANTFORGE، Agent Server بیرونی یک Supervisor مورد اعتماد است و Docker daemon را کنترل می‌کند. خود Agent داخل Execution Container اجرا می‌شود و Docker Socket به آن Container تحویل داده نمی‌شود. این یک سرویس کنترل‌کننده در میزبان است که Containerهای جداگانه می‌سازد؛ قرار نیست یک Docker daemon داخل Agent Container اجرا شود.

### 3.4 محدودیت تصویر یکپارچه و معماری رسمی Docker Conversation

دو روش OpenHands را نباید با یکدیگر اشتباه گرفت:

**الف) تصویر یکپارچه Agent Canvas داخل Docker**

این تصویر Canvas client، Agent Server، Automation Server و ingress را در یک Container بسته‌بندی می‌کند. مستندات رسمی می‌گویند برای اینکه Agent داخل این Container بتواند Containerهای فرزند ایجاد کند، راهنمای استقرار از --privileged استفاده می‌کند و درباره تضعیف جدی مرز ایزولاسیون هشدار می‌دهد. راهنما تصریح می‌کند Rootless Docker نیز محدودیت nested-container این الگو را حل نمی‌کند.

**تصمیم قطعی QUANTFORGE:** این الگوی privileged رد است. Docker Socket نباید به Execution Container عامل داده شود.

**ب) اجرای Agent Canvas روی میزبان + Docker Conversation Runtime**

README رسمی و جاری OpenHands مسیر جداگانه‌ای را مستند می‌کند: Agent Canvas با CLI روی میزبان اجرا می‌شود؛ Canvas و Agent Server بیرونی روی میزبان باقی می‌مانند و درخواست‌ها را به Agent Server/Execution Container مستقل هر Conversation هدایت می‌کنند. پیش‌نیازهای اعلام‌شده شامل Node.js 24 یا جدیدتر، uv و Docker Desktop/Engine در محیط میزبان هستند. نمونه اجرای رسمی از `npm install -g @openhands/agent-canvas` و `OH_CONVERSATION_RUNTIME=docker agent-canvas` استفاده می‌کند.

در این الگو، کنترل‌کننده بیرونی مورد اعتماد باید امکان اجرای فرمان‌های Docker را داشته باشد؛ این دسترسی یک امتیاز حساس در Control Plane است و باید فقط در اختیار حساب/فرایند مورد اعتماد بماند. این با Mount کردن Docker Socket به Agent Execution Container تفاوت دارد؛ مورد دوم برای QUANTFORGE ممنوع است. هر Conversation در Docker Runtime، Agent Server داخلی خود را در Container مستقل اجرا می‌کند.

**اصلاح مهم نسبت به فرضیه قبلی:** «Canvas frontend-only جدا از Agent Server» دیگر معماری مستندشده و انتخاب‌شده ما نیست؛ این تفکیک هنوز اثبات نشده و نباید به‌عنوان مسیر رسمی در نظر گرفته شود. نامزد به‌روز برای آزمون، Agent Canvas CLI روی Ubuntu/WSL به‌عنوان Control Plane مورد اعتماد + Docker Conversation Runtime برای اجرای جداگانه Conversationها است.

این الگو هنوز روی سیستم ما نصب یا آزموده نشده است. باید نسخه دقیق Canvas/SDK، مسیر Docker endpoint، مجوزهای حساب میزبان، bind mounts، احراز هویت API، Loopback-only binding، محدودیت egress، منابع و عدم دسترسی Container عامل به Docker Socket بررسی شوند.

مراجع رسمی:
- [OpenHands README — Multiple Docker Sandboxes](https://github.com/OpenHands/OpenHands/blob/main/README.md)
- [Agent Server Docker Conversation Runtime](https://github.com/OpenHands/software-agent-sdk/blob/main/openhands-agent-server/openhands/agent_server/README.md)
- [Agent Server architecture and security](https://github.com/OpenHands/docs/blob/main/sdk/arch/agent-server.mdx)
- [Agent Canvas Docker backend setup and security warning](https://github.com/OpenHands/docs/blob/main/openhands/usage/agent-canvas/backend-setup/docker.mdx)

### 3.5 Rootless Docker در Ubuntu 24.04 روی WSL — مانع سازگاری باز

Docker برای Rootless به newuidmap و newgidmap و حداقل 65,536 شناسه UID/GID واگذارشده در /etc/subuid و /etc/subgid نیاز دارد.

Docker همچنین مستند کرده که Ubuntu 24.04 و بالاتر استفاده از unprivileged user namespaceها را محدود می‌کند و RootlessKit به AppArmor policy مناسب نیاز دارد. بسته رسمی docker-ce-rootless-extras در مسیر نصب deb، profile مربوط به RootlessKit را فراهم می‌کند؛ بااین‌حال مستند رسمی Ubuntu on WSL می‌گوید AppArmor در WSL نصب است اما فعال نیست، چون Kernel فعلی WSL برخی قابلیت‌ها و patchهای لازم را ندارد.

در نتیجه Rootless Docker روی Ubuntu 24.04 WSL ممکن است به مانع Kernel/AppArmor برخورد کند؛ سازگاری آن تأیید نشده است. پس از امکان اجرای Ubuntu باید LSM/AppArmor، user namespace behavior، kernel configuration و پیش‌نیازهای uidmap را فقط بررسی و تست کنیم. غیرفعال‌کردن محدودیت user namespace، قراردادن RootlessKit در حالت unconfined یا کاهش کنترل‌های امنیتی برای عبور از این مانع مجاز نیست.

### 3.6 گزینه جایگزین مشروط — Docker Desktop

مستند جاری Docker برای Docker Desktop روی Windows، Windows 10 Pro/Enterprise/Education 22H2 با Build 19045، WSL حداقل 2.1.5، حداقل 8 GB RAM، virtualization و سرویس LanmanServer فعال را فهرست کرده است. مشخصات ثبت‌شده سیستم از نظر Build، نسخه WSL، RAM، virtualization و LanmanServer با پیش‌نیازهای پایه تطبیق دارند؛ اما Docker Desktop فقط روی نسخه‌های Windows که هنوز در Microsoft servicing timeline قرار دارند پشتیبانی می‌شود.

Enrollment مشاهده‌شده ESU به‌تنهایی نوع برنامه، مدت پوشش یا پذیرش جاری آن برای معیار پشتیبانی Docker را ثابت نمی‌کند. بنابراین Docker Desktop یک fallback مشروط و بررسی‌نشده است، نه انتخاب فعلی یا نصب مجاز. هیچ خرید یا نصب انجام نشده است.

## 4. معماری نامزد برای میزبان فعلی

```text
Windows 10 Pro
└── WSL2
    └── Ubuntu 24.04
        ├── Agent Canvas CLI + Outer Agent Server (trusted Control Plane)
        │   └── Docker Engine API access (trusted supervisor only)
        └── Rootless Docker Engine (candidate; WSL compatibility unverified)
            └── Per-Conversation Execution Container
                ├── internal Agent Server + Agent
                ├── allowlisted inputs (read-only where feasible)
                ├── mission workspace (writable)
                └── patch + tests + evidence + report
```

این نمودار توپولوژی نامزد را نشان می‌دهد، نه وضعیت نصب‌شده. Agent Canvas/Outer Agent Server باید روی میزبان WSL به‌عنوان Control Plane مورد اعتماد اجرا شود؛ هر Conversation در Docker Runtime، محیط اجرای جداگانه می‌گیرد. دسترسی Docker به Control Plane محدود می‌شود و هرگز به Execution Container عامل منتقل نمی‌شود.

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
| محل VHDX توزیع Ubuntu | D:\WSL\Ubuntu-24.04\ext4.vhdx؛ اندازه 1.37 GB | VERIFIED از Registry Audit در 2026-11-26 |

در ممیزی 2026-11-26، فضای آزاد C برابر 29.96 GB و D برابر 244.56 GB مشاهده شد. فایل VHDX اوبونتو روی D قرار دارد؛ انتقال یا Export/Import مجدد لازم نیست. اعداد فضای آزاد Snapshot همان زمان‌اند، نه تضمین فضای آزاد فعلی.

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
| Rootless Docker installation | NOT INSTALLED; WSL/AppArmor compatibility remains UNVERIFIED / RISK OPEN |
| OpenHands installation | NOT INSTALLED |
| Local LLM installation/benchmark | NOT STARTED |
| Secure Docker conversation runtime test | NOT STARTED; all-in-one Canvas image with --privileged REJECTED; split frontend/Supervisor candidate NOT TESTED |
| Arena M-0003 | BLOCKED / NOT_STARTED؛ موانع هویت، Fork، امنیت و Session همچنان برقرارند |

تا این نقطه هیچ Windows Feature، BIOS، BCD، WSL Distribution، Docker، GitHub permission، Secret یا Repository setting تغییر داده نشده است.

## 8. مراحل بعدی و Gateها

1. ممیزی Read-only محل VHDX تکمیل شد: Ubuntu-24.04 روی D قرار دارد؛ انتقال یا Export/Import لازم نیست.
2. برای فعال‌سازی Windows Optional Feature به نام VirtualMachinePlatform، ابتدا مجوز صریح مالک را دریافت کن. پس از مجوز، فقط دستور Enable با /NoRestart اجرا شود؛ Restart مرحله‌ای مستقل است و پیش از انجام آن نیز باید تأیید روشن مالک دریافت شود.
3. پس از فعال‌سازی و Restart مجاز، فقط ممیزی Read-only داخل Ubuntu اجرا کن: WSL status، systemd، Kernel/LSM/AppArmor، unprivileged user namespace behavior، uidmap، subuid/subgid، cgroup v2 و فضای فایل‌سیستم.
4. Rootless Docker را فقط در صورت عبور از پیش‌نیازها و بدون تضعیف AppArmor یا user-namespace policy آزمایش کن. اگر این ترکیب پشتیبانی امنیتی کافی نداشت، آن را BLOCKED اعلام کن.
5. Docker Desktop فقط به‌عنوان fallback و پس از تأیید رسمی Windows 10 ESU/servicing eligibility و شرایط مجوز ارزیابی شود؛ در حال حاضر نصب یا انتخاب نشده است.
6. پس از اثبات محیط اجرا، ابتدا یک پروژه Synthetic و بی‌خطر را با یک Agent اجرا کن؛ هیچ Canonical Source، Credential، MT5 یا Broker به آن داده نشود.
7. خروجی پذیرش: Patch، تست‌های واقعاً اجراشده، Evidence Manifest شامل SHA-256 و Final Report؛ سپس Review مستقل.
8. تنها پس از Benchmark و Review می‌توان درباره استفاده از این Runtime به‌عنوان بستر داخلی Arena تصمیم گرفت.

## 9. اختیارات ممنوع و شرط توقف

- هیچ تغییر Windows/BIOS/BCD/WSL/Docker بدون مجوز صریح مالک انجام نشود.
- فعال‌سازی `VirtualMachinePlatform`، Restart، انتقال VHDX، نصب Docker یا نصب Agent هنوز مجاز نشده‌اند.
- Docker Socket، Host filesystem گسترده، Windows drives، secrets و GitHub write credentials به Agent داده نشوند.
- `--privileged`، host networking، force-push، self-approval، self-merge و دسترسی مستقیم به Canonical ممنوع‌اند.
- اگر Rootless Docker یا تنظیمات فعلی Agent Server نتوانند مرز امنیتی پذیرفتنی بسازند، اجرا متوقف و گزینه امن دیگری بررسی شود.
- AppArmor یا محدودیت‌های unprivileged user namespace برای دور زدن خطای Rootless Docker غیرفعال یا تضعیف نشوند.
- Agent Canvas یکپارچه با --privileged و هر طرحی که Docker Socket را به Agent Execution Container بدهد ممنوع است.
- این سند مجوز اجرای M-0003، نوشتن در Arena، تغییر Permission/Ruleset یا تغییر Branch نیست.

## 10. مرجعیت و تغییرات

این سند مرجع تصمیم‌های مربوط به هزینه، انتخاب بستر Agent محلی و پیش‌نیازهای امنیتی آن است. وضعیت زنده میزبان در Current Session Handoff ثبت می‌شود. هر تغییر در Runtime نهایی، مدل هزینه، دسترسی شبکه، Mountها، identity یا مرزهای اعتماد باید با نسخه جدید و Decision Register هماهنگ شود.

| Source | استفاده |
|---|---|
| [OpenHands](https://github.com/OpenHands/OpenHands) | کد Agent Canvas و مجوز پروژه |
| [OpenHands Agent Server](https://github.com/OpenHands/software-agent-sdk) | رفتار Agent Server و Execution Runtime |
| [Docker Rootless](https://docs.docker.com/engine/security/rootless/) | مبانی اجرای Daemon بدون Root |
| [Microsoft WSL](https://learn.microsoft.com/windows/wsl/) | پیش‌نیازها و محدودیت‌های WSL2 |


## 11. Storage audit and architecture revision — 2026-11-26

- Ubuntu registry audit verified Ubuntu-24.04, WSL Version 2, BasePath D:\WSL\Ubuntu-24.04, VHDX ext4.vhdx, size 1.37 GB.
- Drive space at audit: C: 29.96 GB; D: 244.56 GB.
- Storage decision: retain Ubuntu and future WSL-side project data on D:. No distro migration, export/import or registry change is required.
- Official OpenHands Agent Canvas Docker deployment documentation was reviewed. The all-in-one image requires --privileged when the Agent itself must launch child containers; the official guide warns this weakens isolation and that Rootless Docker does not solve the nested-container restriction in that image. QUANTFORGE rejects this deployment pattern.
- Revised candidate: frontend-only Agent Canvas + trusted host-side Agent Server using the SDK Docker Conversation Runtime + Rootless Docker, with Docker Socket restricted to the trusted Supervisor and not mounted into Agent Execution Containers.
- Docker's Rootless guide documents Ubuntu 24.04 unprivileged-user-namespace/AppArmor requirements. Ubuntu on WSL documents AppArmor as installed but not enabled because of missing WSL kernel features/patches. Rootless compatibility on this WSL host is therefore a material UNVERIFIED risk.
- Docker Desktop is retained only as a conditional fallback: its current Windows 10 22H2 / WSL / hardware baseline is broadly met, but servicing-timeline/ESU eligibility remains unverified.
- No system modification, restart, Docker/Agent installation, paid service activation or repository security change occurred.

Sources:
- https://github.com/OpenHands/docs/blob/main/openhands/usage/agent-canvas/backend-setup/docker.mdx
- https://github.com/OpenHands/software-agent-sdk/blob/main/openhands-agent-server/openhands/agent_server/README.md
- https://docs.docker.com/engine/security/rootless/
- https://docs.docker.com/engine/security/rootless/troubleshoot/
- https://ubuntu.com/wsl/docs/stable/explanation/security-overview/
- https://docs.docker.com/desktop/setup/install/windows-install/
- https://learn.microsoft.com/en-us/windows/wsl/install-manual/


## 12. OpenHands current upstream execution model clarification — 2026-11-26

- Current OpenHands README documents a host-run Agent Canvas CLI path for multiple Docker sandboxes: Node.js 24+, uv, and Docker Desktop/Engine; Canvas and the outer Agent Server run on the host and route each conversation to its own Docker container.
- Current Agent Server SDK README confirms `OH_CONVERSATION_RUNTIME=docker` provisions an isolated Docker container with an internal Agent Server for each conversation.
- This corrects the previous unverified assumption that the supported deployment is a frontend-only Canvas separated from an independently hosted Agent Server. That split is not the upstream documented path and remains unproven.
- Updated candidate: host-run Agent Canvas CLI + trusted outer Agent Server as the Control Plane, connected to a Docker endpoint; per-conversation Execution Containers run the Agent. Docker control permission is a sensitive Control Plane privilege and must not be exposed inside Agent Execution Containers.
- The all-in-one Canvas Docker image with `--privileged` remains REJECTED.
- Rootless Docker on Ubuntu 24.04 WSL remains UNVERIFIED due AppArmor/user-namespace compatibility. The host-run CLI route does not remove the need for a working Docker Engine endpoint.
- Next preflight must verify Node.js 24+, uv, Docker endpoint integration, user/service permissions, bind-mount path consistency, auth, localhost binding, egress and container hardening only after WSL is operational. No installation is authorized yet.
