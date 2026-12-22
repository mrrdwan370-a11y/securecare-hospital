"""Arabic translations for the SecureCare interface.

Key   = the English text used in the templates and in the Python code (msgid).
Value = the Arabic text shown when the interface language is Arabic.

tools/build_locale.py turns this dictionary into
locale/ar/LC_MESSAGES/django.po and django.mo, so the whole interface can be
switched to Arabic without touching a single template.
"""

TRANSLATIONS = {
    # --- navigation, brand, shell ---
    "SecureCare": "سيكيور كير",
    "Hospital": "مستشفى",
    "Home": "الرئيسية",
    "Specialties": "التخصصات",
    "Doctors": "الأطباء",
    "Contact": "اتصل بنا",
    "Dashboard": "لوحة التحكم",
    "Login": "تسجيل الدخول",
    "Log in": "دخول",
    "Log out": "خروج",
    "Register": "تسجيل حساب",
    "Language": "اللغة",
    "Arabic": "العربية",
    "English": "الإنجليزية",
    "Dark mode": "الوضع الليلي",
    "Toggle navigation": "إظهار القائمة",
    "Quick links": "روابط سريعة",
    "Medical specialties": "التخصصات الطبية",
    "Our doctors": "أطباؤنا",
    "Contact us": "اتصل بنا",
    "Create an account": "إنشاء حساب",
    "Sun - Thu, 8:00 AM - 8:00 PM": "من الأحد للخميس، ٨ صباحًا - ٨ مساءً",
    "Emergency": "الطوارئ",
    "24 / 7 emergency department": "قسم طوارئ يعمل ٢٤ ساعة",
    "University cybersecurity project (Option 2: Secure Web Application).":
        "مشروع جامعي في أساسيات الأمن السيبراني (الخيار الثاني: تطبيق ويب آمن).",
    "Built with Django & Bootstrap 5": "مبني بـ Django وBootstrap 5",
    "Modern medical consultations, doctor scheduling and secure online appointment booking.":
        "استشارات طبية حديثة، وجدولة أطباء، وحجز مواعيد أونلاين بشكل آمن.",
    "SecureCare Hospital - book your appointment online with our consultants.":
        "مستشفى سيكيور كير - احجز موعدك أونلاين مع أطبائنا.",

    # --- home page ---
    "Book your appointment online": "احجز موعدك أونلاين",
    "Secure appointment booking": "حجز مواعيد آمن",
    "Care you can trust, booked in a minute.": "رعاية تثق فيها، وحجز في دقيقة.",
    "SecureCare Hospital brings consultants from ten specialties together in one place. Choose your specialty, pick a doctor, see the real free slots and confirm your visit.":
        "مستشفى سيكيور كير بيجمع استشاريين من عشرة تخصصات في مكان واحد. اختار التخصص، وبعدها الدكتور، وشوف الأوقات الفاضية الحقيقية، وأكد زيارتك.",
    "Book an appointment": "احجز موعد",
    "Meet the doctors": "تعرّف على الأطباء",
    "Your data is protected: encrypted passwords, role-based access and audit logging.":
        "بياناتك محمية: كلمات سر مشفّرة، وصلاحيات حسب الدور، وتسجيل كامل للعمليات.",
    "Today at SecureCare": "اليوم في سيكيور كير",
    "Live": "مباشر",
    "Specialist clinics": "عيادات تخصصية",
    "Cardiology, neurology, pediatrics and more": "القلب والأعصاب والأطفال وأكثر",
    "Real free slots": "أوقات فاضية حقيقية",
    "Availability comes straight from each doctor's schedule": "الأوقات جاية مباشرة من جدول كل دكتور",
    "No double booking": "مفيش حجز مكرر",
    "Checked on the server and in the database": "بيتم التأكد منها في السيرفر وفي قاعدة البيانات",
    "Emergency 24/7": "طوارئ ٢٤/٧",
    "Call 123 at any time": "اتصل على ١٢٣ في أي وقت",
    "About the hospital": "عن المستشفى",
    "A modern hospital built around the patient": "مستشفى حديث مبني حول المريض",
    "SecureCare Hospital offers medical consultations, doctor scheduling and appointment booking for three roles: patient, doctor and administrator.":
        "مستشفى سيكيور كير بيقدّم استشارات طبية وجدولة أطباء وحجز مواعيد لثلاثة أدوار: المريض والدكتور والأدمن.",
    "Consultations": "الاستشارات",
    "Ten medical specialties, each with its own consultants and clinics.":
        "عشرة تخصصات طبية، كل تخصص له استشاريين وعيادات.",
    "Doctor scheduling": "جدولة الأطباء",
    "Weekly working windows, slot lengths, vacations and hospital holidays.":
        "مواعيد عمل أسبوعية، ومدة كل موعد، وإجازات، وأيام عطلات المستشفى.",
    "Appointment booking": "حجز المواعيد",
    "Patients see only real free slots and get a confirmation with a status.":
        "المريض بيشوف الأوقات الفاضية الحقيقية بس، وبياخد تأكيد بحالة الموعد.",
    "Our departments": "أقسامنا",
    "Every specialty below is stored in the database, so the administrator can add or edit them at any time.":
        "كل تخصص هنا متخزّن في قاعدة البيانات، فالأدمن يقدر يضيف أو يعدّل في أي وقت.",
    "No specialties yet.": "مفيش تخصصات لسه.",
    "See all specialties": "شوف كل التخصصات",
    "Featured doctors": "أطباء مميزون",
    "Consultants you can book today": "استشاريين تقدر تحجز معاهم النهارده",
    "Fee": "الرسوم",
    "EGP": "جنيه",
    "View and book": "عرض وحجز",
    "No doctors are available right now.": "مفيش أطباء متاحين حاليًا.",
    "How it works": "إزاي بيشتغل",
    "Booking in four steps": "الحجز في أربع خطوات",
    "Choose a specialty": "اختار التخصص",
    "Pick the department that matches your complaint.": "اختار القسم اللي يناسب شكوتك.",
    "Choose a doctor": "اختار الدكتور",
    "Compare consultants, clinics and fees.": "قارن بين الاستشاريين والعيادات والرسوم.",
    "Pick a free slot": "اختار وقت فاضي",
    "Only real free times from the doctor's schedule are shown.":
        "بنعرض الأوقات الفاضية الحقيقية من جدول الدكتور بس.",
    "Confirm": "تأكيد",
    "The doctor approves or rejects; you can cancel any time.":
        "الدكتور بيوافق أو يرفض، وأنت تقدر تلغي في أي وقت.",
    "Create a patient account": "أنشئ حساب مريض",
    "Contact information": "معلومات الاتصال",
    "We are here for you": "إحنا موجودين علشانك",
    "Call us, write to us, or simply walk in. The emergency department never closes.":
        "اتصل بينا أو ابعتلنا أو تعالى بنفسك. قسم الطوارئ مش بيقفل.",
    "Address": "العنوان",
    "Phone": "الهاتف",
    "Email": "البريد الإلكتروني",
    "Working hours": "مواعيد العمل",

    # --- contact ---
    "Send a message to the hospital": "ابعت رسالة للمستشفى",
    "The message is stored in the hospital system and reviewed by the administration.":
        "الرسالة بتتخزن في نظام المستشفى وبتتراجع من الإدارة.",
    "Send message": "إرسال الرسالة",
    "Hospital details": "بيانات المستشفى",
    "Note for the reviewer": "ملاحظة للمراجع",
    "The contact form is a normal public form: it is CSRF-protected, validated on the server, and the submitted text is escaped by the template engine before it is displayed anywhere.":
        "فورم الاتصال فورم عام عادي: محمي من CSRF، وبيتحقق منه في السيرفر، والنص اللي بيتبعت بيتم تهريبه قبل ما يظهر في أي مكان.",

    # --- auth ---
    "Sign in to %(name)s": "تسجيل الدخول إلى %(name)s",
    "Patients, doctors and administrators use the same login page.":
        "المريض والدكتور والأدمن كلهم بيستخدموا نفس صفحة الدخول.",
    "New patient?": "مريض جديد؟",
    "After five wrong attempts the account is locked for a few minutes.":
        "بعد خمس محاولات غلط، الحساب بيتقفل كام دقيقة.",
    "Create a patient account": "إنشاء حساب مريض",
    "Create your patient account": "أنشئ حساب المريض بتاعك",
    "Registration always creates a patient account. Doctor and administrator accounts are created by the hospital administration.":
        "التسجيل بينشئ حساب مريض دايمًا. حسابات الأطباء والأدمن بتتعمل من إدارة المستشفى.",
    "Create account": "إنشاء الحساب",
    "Already registered?": "مسجل قبل كده؟",
    "My profile": "ملفي الشخصي",
    "Keep your contact details up to date so the hospital can reach you.":
        "خلّي بيانات الاتصال محدّثة علشان المستشفى تقدر توصلك.",
    "Back to dashboard": "رجوع للوحة التحكم",
    "Save changes": "حفظ التغييرات",

    # --- hospital browsing ---
    "Ten departments, each with its own consultants. Data comes from the database.":
        "عشرة أقسام، كل قسم له استشاريين. البيانات جاية من قاعدة البيانات.",
    "View doctors": "عرض الأطباء",
    "No specialties have been added yet.": "مفيش تخصصات اتضافت لسه.",
    "Doctors in this specialty": "أطباء هذا التخصص",
    "No doctors are available in this specialty yet.": "مفيش أطباء متاحين في التخصص ده لسه.",
    "Our team": "فريقنا",
    "Find a doctor": "دوّر على دكتور",
    "Filter by specialty or search by name and clinic.": "فلتر بالتخصص أو ابحث بالاسم والعيادة.",
    "Specialty": "التخصص",
    "All specialties": "كل التخصصات",
    "Search": "بحث",
    "Filter": "تصفية",
    "No doctor matches this filter.": "مفيش دكتور مطابق للفلتر ده.",
    "Previous": "السابق",
    "Next": "التالي",
    "About the doctor": "عن الدكتور",
    "Weekly schedule": "الجدول الأسبوعي",
    "Day": "اليوم",
    "Working hours": "مواعيد العمل",
    "Slot": "مدة الموعد",
    "Max appointments": "أقصى عدد مواعيد",
    "No published working hours yet.": "مفيش مواعيد عمل منشورة لسه.",
    "Accepting appointments": "بيستقبل مواعيد",
    "Profile": "الملف",
    "years": "سنة",
    "years of experience": "سنوات خبرة",
    "Clinic": "العيادة",
    "Consultation fee": "رسوم الاستشارة",

    # --- booking ---
    "1. Choose a day": "١. اختار اليوم",
    "2. Choose a time": "٢. اختار الوقت",
    "3. Reason for the visit": "٣. سبب الزيارة",
    "free": "متاح",
    "closed": "مغلق",
    "The hospital is closed on": "المستشفى مغلق يوم",
    "public holiday": "عطلة رسمية",
    "Please pick another day.": "اختار يوم تاني.",
    "The doctor is on leave on": "الدكتور في إجازة يوم",
    "No free slots on": "مفيش أوقات فاضية يوم",
    "Try another day above.": "جرّب يوم تاني من فوق.",
    "Every booking is validated again on the server.": "كل حجز بيتحقق منه تاني في السيرفر.",
    "Confirm booking": "تأكيد الحجز",
    "Slot length from the doctor's schedule": "مدة الموعد حسب جدول الدكتور",
    "Status starts as": "الحالة بتبدأ",
    "until the doctor approves": "لحد ما الدكتور يوافق",
    "Appointment": "الموعد",
    "Created": "تم الإنشاء",
    "Date": "التاريخ",
    "Time": "الوقت",
    "Patient": "المريض",
    "Doctor": "الدكتور",
    "Reason for the visit": "سبب الزيارة",
    "Back to the home page": "رجوع للصفحة الرئيسية",
    "Cancel appointment": "إلغاء الموعد",
    "This page checks ownership on the server: another patient opening this URL gets 403 and the attempt is logged.":
        "الصفحة دي بتتحقق من ملكية الموعد في السيرفر: أي مريض تاني يفتح الرابط ده بياخد 403 والمحاولة بتتسجل.",
    "My appointments": "مواعيدي",
    "Every appointment that belongs to your account.": "كل المواعيد اللي على حسابك.",
    "Book new appointment": "احجز موعد جديد",
    "All statuses": "كل الحالات",
    "Pending": "قيد الانتظار",
    "Approved": "تمت الموافقة",
    "Rejected": "مرفوض",
    "Cancelled": "ملغي",
    "Completed": "مكتمل",
    "Open": "فتح",
    "No appointments yet.": "مفيش مواعيد لسه.",
    "Book your first one": "احجز أول موعد",
    "Doctor": "الدكتور",
    "Status": "الحالة",
    "Actions": "إجراءات",

    # --- dashboards ---
    "Patient area": "منطقة المريض",
    "Doctor area": "منطقة الدكتور",
    "Account": "الحساب",
    "Public website": "الموقع العام",
    "Overview": "نظرة عامة",
    "Management": "الإدارة",
    "Security": "الأمان",
    "Patients": "المرضى",
    "Schedules": "الجداول",
    "Doctor time off": "إجازات الأطباء",
    "Holidays": "العطلات",
    "Appointments": "المواعيد",
    "Activity log": "سجل النشاط",
    "Django admin": "لوحة Django",
    "My schedule": "جدولي",
    "Pending requests": "طلبات قيد الانتظار",
    "Welcome back, %(name)s": "أهلًا بعودتك، %(name)s",
    "Here is what is happening with your appointments.": "ده اللي بيحصل في مواعيدك.",
    "Total": "الإجمالي",
    "Upcoming appointments": "المواعيد القادمة",
    "View all": "عرض الكل",
    "Previous appointments": "المواعيد السابقة",
    "No upcoming appointments.": "مفيش مواعيد قادمة.",
    "Nothing in your history yet.": "مفيش حاجة في سجلك لسه.",
    "Notifications": "الإشعارات",
    "No new notifications.": "مفيش إشعارات جديدة.",
    "Edit profile": "تعديل الملف",
    "No phone saved": "مفيش رقم محفوظ",
    "Today": "النهارده",
    "Today's list": "قائمة النهارده",
    "No appointments today.": "مفيش مواعيد النهارده.",
    "All appointments": "كل المواعيد",
    "No pending requests.": "مفيش طلبات قيد الانتظار.",
    "No schedule assigned yet. Contact the administration.": "مفيش جدول متعيّن لسه. كلّم الإدارة.",
    "Open my schedule": "افتح جدولي",
    "Next appointments": "المواعيد الجاية",
    "Nothing scheduled yet.": "مفيش حاجة متجدولة لسه.",
    "Only the appointments assigned to you are shown here.": "بيظهر هنا المواعيد المسندة ليك بس.",
    "No appointments match this filter.": "مفيش مواعيد مطابقة للفلتر ده.",
    "Approve": "موافقة",
    "Reject": "رفض",
    "Mark completed": "تمييز كمكتمل",
    "Weekly view": "العرض الأسبوعي",
    "No schedule has been assigned to you yet.": "مفيش جدول اتخصصلك لسه.",
    "My time off": "إجازاتي",
    "No time off recorded.": "مفيش إجازات مسجلة.",
    "Upcoming hospital holidays": "عطلات المستشفى القادمة",
    "No holidays scheduled.": "مفيش عطلات مجدولة.",
    "Your weekly working windows are set by the hospital administration.":
        "مواعيد عملك الأسبوعية بتتحدد من إدارة المستشفى.",

    # --- administrator ---
    "Administrator dashboard": "لوحة تحكم الأدمن",
    "Full overview of the hospital activity.": "نظرة كاملة على نشاط المستشفى.",
    "New doctor": "دكتور جديد",
    "New specialty": "تخصص جديد",
    "Latest appointments": "أحدث المواعيد",
    "Manage all": "إدارة الكل",
    "Pending approval": "بانتظار الموافقة",
    "Nothing pending.": "مفيش حاجة معلّقة.",
    "System activity": "نشاط النظام",
    "Full log": "السجل الكامل",
    "No activity recorded yet.": "مفيش نشاط مسجل لسه.",
    "Review": "مراجعة",
    "Medical specialties": "التخصصات الطبية",
    "record(s)": "سجل",
    "Search by name": "ابحث بالاسم",
    "English": "الإنجليزية",
    "Arabic": "العربية",
    "Icon": "الأيقونة",
    "Active": "مفعّل",
    "Hidden": "مخفي",
    "Edit": "تعديل",
    "Delete": "حذف",
    "No specialties.": "مفيش تخصصات.",
    "Doctor": "الدكتور",
    "Specialty": "التخصص",
    "Account": "الحساب",
    "Bookable": "متاح للحجز",
    "Disabled": "معطّل",
    "Enable": "تفعيل",
    "Disable": "تعطيل",
    "Search name or specialty": "ابحث بالاسم أو التخصص",
    "No doctors.": "مفيش أطباء.",
    "Doctor schedules": "جداول الأطباء",
    "Weekly working windows; the booking engine reads these directly.":
        "مواعيد العمل الأسبوعية؛ محرك الحجز بيقرأها مباشرة.",
    "Time off": "الإجازات",
    "New window": "فترة جديدة",
    "All doctors": "كل الأطباء",
    "From": "من",
    "To": "إلى",
    "Max": "الأقصى",
    "Inactive": "غير مفعّل",
    "No schedule windows yet.": "مفيش فترات عمل لسه.",
    "Vacations and temporary absences block booking automatically.":
        "الإجازات والغياب المؤقت بيمنع الحجز تلقائيًا.",
    "Add period": "إضافة فترة",
    "Type": "النوع",
    "Note": "ملاحظة",
    "No time-off periods.": "مفيش فترات إجازة.",
    "Hospital holidays": "عطلات المستشفى",
    "No appointments are allowed on an active holiday.": "مفيش مواعيد مسموحة في يوم عطلة مفعّل.",
    "New holiday": "عطلة جديدة",
    "Name (EN)": "الاسم (إنجليزي)",
    "Name (AR)": "الاسم (عربي)",
    "No holidays.": "مفيش عطلات.",
    "patient account(s)": "حساب مريض",
    "Search username, name, email or phone": "ابحث باسم المستخدم أو الاسم أو البريد أو الهاتف",
    "Username": "اسم المستخدم",
    "Joined": "تاريخ التسجيل",
    "Activate": "تفعيل",
    "Deactivate": "تعطيل",
    "No patients.": "مفيش مرضى.",
    "Appointment bookings": "حجوزات المواعيد",
    "Patient or doctor": "مريض أو دكتور",
    "Change status": "تغيير الحالة",
    "Set": "تعيين",
    "System activity log": "سجل نشاط النظام",
    "Every login, booking, admin change and blocked attempt is recorded here.":
        "كل تسجيل دخول وحجز وتعديل من الأدمن ومحاولة ممنوعة بتتسجل هنا.",
    "Action or description": "الإجراء أو الوصف",
    "All severities": "كل المستويات",
    "When": "الوقت",
    "Action": "الإجراء",
    "User": "المستخدم",
    "Description": "الوصف",
    "Object": "العنصر",
    "IP": "العنوان",
    "Severity": "الخطورة",
    "No log entries.": "مفيش سجلات.",
    "critical": "حرج",
    "warning": "تحذير",
    "info": "معلومة",
    "Delete record": "حذف سجل",
    "Are you sure you want to delete": "متأكد إنك عايز تحذف",
    "? This action is written to the audit log and cannot be undone.":
        "؟ الإجراء ده بيتسجل في سجل النشاط ومش ممكن التراجع عنه.",
    "Cancel": "إلغاء",
    "New record": "سجل جديد",
    "All changes are written to the audit log with your username and IP address.":
        "كل التغييرات بتتسجل في سجل النشاط باسم المستخدم وعنوان IP.",
    "Save": "حفظ",

    # --- errors ---
    "403 - Access denied": "٤٠٣ - ممنوع الدخول",
    "Your role is not allowed to open this page. This check happens on the server, so changing the URL does not help.":
        "دورك مش مسموح له يفتح الصفحة دي. التحقق بيحصل في السيرفر، فتغيير الرابط مش هيفيد.",
    "Go to my dashboard": "روح للوحة التحكم",
    "404 - Page not found": "٤٠٤ - الصفحة غير موجودة",
    "The page you asked for does not exist.": "الصفحة اللي طلبتها مش موجودة.",
    "500 - Something went wrong": "٥٠٠ - حصل خطأ",
    "The error was logged. In production the technical details are never shown to the visitor.":
        "الخطأ اتسجل. في بيئة الإنتاج التفاصيل التقنية مش بتظهر للزائر أبدًا.",

    # --- security lab ---
    "Security lab (isolated)": "معمل الأمان (معزول)",
    "Isolated security lab.": "معمل أمان معزول.",
    "This page exists only when": "الصفحة دي موجودة بس لما",
    "and it accepts local connections only.": "وبتقبل اتصالات محلية بس.",
    "It uses a separate table of fake records, never the real accounts.":
        "بتستخدم جدول منفصل ببيانات وهمية، ومش بتلمس الحسابات الحقيقية.",
    "Vulnerable endpoint (by design)": "نقطة ضعف مقصودة",
    "Builds SQL with string formatting, so it is injectable. This is what sqlmap attacks during the demonstration.":
        "بتبني استعلام SQL بـ string formatting، فبالتالي قابلة للحقن. ده اللي sqlmap بتهاجمه في العرض.",
    "Run vulnerable query": "نفّذ الاستعلام الضعيف",
    "Safe endpoint": "النقطة الآمنة",
    "The same feature with a parameterised query. The same attack input returns nothing.":
        "نفس الفيتشر بستعلام parameterised. نفس مدخلات الهجوم بترجع فاضي.",
    "Run safe query": "نفّذ الاستعلام الآمن",
    "Sample records in the lab table": "بيانات وهمية في جدول المعمل",
    "Lab result": "نتيجة المعمل",
    "Input:": "المدخل:",
    "Query that ran": "الاستعلام اللي اتنفذ",
    "Database error:": "خطأ في قاعدة البيانات:",
    "No rows returned.": "مفيش صفوف رجعت.",
    "Back to the lab": "رجوع للمعمل",
    "Full name": "الاسم الكامل",
    "Role": "الدور",
    "ID": "المعرّف",

    # --- short labels used in tables and buttons ---
    "Book": "احجز",
    "Departments": "الأقسام",
    "Emergency: 123": "الطوارئ: ١٢٣",
    "LAB_MODE=True": "LAB_MODE=True",
    "New appointment": "موعد جديد",
    "Reason": "السبب",
    "View &amp; book": "عرض وحجز",
    "Care you can trust,": "رعاية تثق فيها،",
    "booked in a minute.": "وحجز في دقيقة.",

    # --- short labels used in tables and buttons ---
    "Book": "احجز",
    "Departments": "الأقسام",
    "Emergency: 123": "الطوارئ: ١٢٣",
    "LAB_MODE=True": "LAB_MODE=True",
    "New appointment": "موعد جديد",
    "Reason": "السبب",
    "View &amp; book": "عرض وحجز",
    "Care you can trust,": "رعاية تثق فيها،",
    "booked in a minute.": "وحجز في دقيقة.",

    "The contact form is a normal public form: it is CSRF-protected, validated on the server, and the submitted text is escaped by the template engine before it is displayed anywhere.":
        "فورم الاتصال فورم عام عادي: محمي من CSRF، وبيتحقق منه في السيرفر، والنص اللي بيتبعت بيتم تهريبه قبل ما يظهر في أي مكان.",
    "and it accepts local connections only. It uses a separate table of fake records, never the real accounts.":
        "وبتقبل اتصالات محلية بس، وبتستخدم جدول منفصل ببيانات وهمية ومش بتلمس الحسابات الحقيقية.",

    # --- form labels ---
    "First name": "الاسم الأول",
    "Last name": "اسم العائلة",
    "Gender": "النوع",
    "Date of birth": "تاريخ الميلاد",
    "Subject": "الموضوع",
    "Message": "الرسالة",
    # --- flash messages and validation errors ---
    "Your account was created. You can log in now.": "تم إنشاء حسابك. تقدر تسجل الدخول الآن.",
    "This account is deactivated. Contact the hospital administration.":
        "الحساب ده معطّل. كلّم إدارة المستشفى.",
    "Too many failed attempts. The account is now locked for a few minutes.":
        "محاولات فاشلة كتير. الحساب اتقفل كام دقيقة.",
    "You have been logged out.": "تم تسجيل الخروج.",
    "Your profile was updated.": "تم تحديث ملفك الشخصي.",
    "Your message was received. The hospital will contact you.":
        "وصلت رسالتك. المستشفى هيتواصل معاك.",
    "Please correct the errors in the form.": "صحّح الأخطاء اللي في الفورم.",
    "The doctor is not available on that date.": "الدكتور مش متاح في اليوم ده.",
    "There are no free slots on that date. Please choose another day.":
        "مفيش أوقات فاضية في اليوم ده. اختار يوم تاني.",
    "That time slot is not available any more. Please pick another slot.":
        "الوقت ده مش متاح خلاص. اختار وقت تاني.",
    "Your appointment request was sent to the doctor.": "طلب الموعد اتبعت للدكتور.",
    "Your appointment was cancelled and the slot is free again.":
        "تم إلغاء الموعد والوقت رجع متاح تاني.",
    "You cannot deactivate an administrator account.": "مش ممكن تعطّل حساب أدمن.",

    "SecureCare Hospital is a fictional hospital created for a university cybersecurity project. It offers medical consultations, doctor scheduling and appointment booking for three roles: patient, doctor and administrator.":
        "مستشفى سيكيور كير مستشفى خيالي اتعمل لمشروع جامعي في أساسيات الأمن السيبراني، وبيقدّم استشارات طبية وجدولة أطباء وحجز مواعيد لثلاثة أدوار: المريض والدكتور والأدمن.",

    # --- leftovers found by the Arabic UI sweep ---
    "Book with":
        "احجز مع",
    "%(count)s free":
        "متاح %(count)s",
    "The hospital is closed on %(day)s (public holiday). Please pick another day.":
        "المستشفى مقفول يوم %(day)s (إجازة رسمية). اختار يوم تاني.",
    "The doctor is on leave on %(day)s. Please pick another day.":
        "الدكتور في إجازة يوم %(day)s. اختار يوم تاني.",
    "No free slots on %(day)s. Try another day above.":
        "مفيش أوقات فاضية يوم %(day)s. جرّب يوم تاني من اللي فوق.",
    "Doctor dashboard":
        "لوحة الدكتور",
    "Patient dashboard":
        "لوحة المريض",
    "Welcome back, %(name)s":
        "أهلاً بيك تاني يا %(name)s",
    "anonymous":
        "زائر",
    "Create":
        "إضافة",
    "Profile details are being updated.":
        "بيانات الملف الشخصي بتتحدّث.",
    "Administrator":
        "أدمن",
    "Info":
        "معلومة",
    "Warning":
        "تحذير",
    "Critical":
        "خطير",
    "Admin area access denied":
        "محاولة دخول مرفوضة على منطقة الإدارة",
    "Appointment booked":
        "تم حجز موعد",
    "Appointment cancelled":
        "تم إلغاء موعد",
    "Appointment status changed":
        "تم تغيير حالة موعد",
    "Doctor created":
        "تمت إضافة دكتور",
    "Doctor updated":
        "تم تحديث بيانات دكتور",
    "Blocked attempt to open another patient's record":
        "محاولة مرفوضة لفتح سجل مريض تاني",
    "Login blocked after repeated failures":
        "تم منع الدخول بعد محاولات فاشلة متكررة",
    "Failed login":
        "محاولة دخول فاشلة",
    "Successful login":
        "دخول ناجح",
    "Logout":
        "تسجيل خروج",
    "Patient registered":
        "تم تسجيل مريض جديد",
    "Profile updated":
        "تم تحديث الملف الشخصي",
    "Registration rejected":
        "تم رفض التسجيل",
    "Schedule created":
        "تمت إضافة جدول",
    "Schedule updated":
        "تم تحديث جدول",
    "Specialty created":
        "تمت إضافة تخصص",
    "Specialty updated":
        "تم تحديث تخصص",
    "Doctor time off added":
        "تمت إضافة إجازة لدكتور",
    "Monday":
        "الإثنين",
    "Tuesday":
        "الثلاثاء",
    "Wednesday":
        "الأربعاء",
    "Thursday":
        "الخميس",
    "Friday":
        "الجمعة",
    "Saturday":
        "السبت",
    "Sunday":
        "الأحد",
    "%(counter)s pending request":
        (
            "مفيش طلبات في الانتظار",
            "طلب واحد في الانتظار",
            "طلبين في الانتظار",
            "%(counter)s طلبات في الانتظار",
            "%(counter)s طلب في الانتظار",
            "%(counter)s طلب في الانتظار",
        ),
    "%(counter)s year of experience":
        (
            "من غير خبرة سابقة",
            "سنة خبرة واحدة",
            "سنتين خبرة",
            "%(counter)s سنين خبرة",
            "%(counter)s سنة خبرة",
            "%(counter)s سنة خبرة",
        ),
    "%(counter)s year":
        (
            "0 سنة",
            "سنة",
            "سنتين",
            "%(counter)s سنين",
            "%(counter)s سنة",
            "%(counter)s سنة",
        ),
    "%(counter)s yr":
        (
            "0 سنة",
            "سنة",
            "سنتين",
            "%(counter)s سنين",
            "%(counter)s سنة",
            "%(counter)s سنة",
        ),

    # --- audit log sentences ---
    "patient":
        "مريض",
    "doctor":
        "دكتور",
    "administrator":
        "أدمن",
    "New patient account: %(who)s":
        "حساب مريض جديد: %(who)s",
    "Invalid registration form":
        "فورم تسجيل غير صحيح",
    "Locked login attempt: %(who)s":
        "محاولة دخول متوقفة للحساب: %(who)s",
    "User %(who)s logged in as %(role)s":
        "المستخدم %(who)s دخل بصلاحية %(role)s",
    "Failed login for %(who)s":
        "محاولة دخول فاشلة للحساب %(who)s",
    "User %(who)s logged out":
        "المستخدم %(who)s خرج من الحساب",
    "Patient updated own profile":
        "المريض حدّث ملفه الشخصي",
    "Patient %(who)s booked %(doctor)s on %(when)s":
        "المريض %(who)s حجز مع %(doctor)s يوم %(when)s",
    "User %(who)s tried to open appointment #%(pk)s of another user":
        "المستخدم %(who)s حاول يفتح الموعد #%(pk)s بتاع مستخدم تاني",
    "Patient %(who)s cancelled appointment #%(pk)s":
        "المريض %(who)s ألغى الموعد #%(pk)s",
    "Appointment %(what)s":
        "الموعد %(what)s",

    # --- small connectives used in the notification list ---
    "on":
        "يوم",
    "at":
        "الساعة",

    # --- form placeholders ---
    "Describe your symptoms or the reason for the visit":
        "اكتب الأعراض أو سبب الزيارة",
    "Doctor name, clinic or specialty":
        "اسم الدكتور أو العيادة أو التخصص",

    "Appointment approved":
        "تمت الموافقة على الموعد",
    "Appointment rejected":
        "تم رفض الموعد",
    "Doctor %(who)s set appointment #%(pk)s to %(what)s":
        "الدكتور %(who)s غيّر حالة الموعد #%(pk)s إلى %(what)s",
    "Admin set appointment #%(pk)s to %(what)s":
        "الأدمن غيّر حالة الموعد #%(pk)s إلى %(what)s",
    "approved":
        "مقبول",
    "rejected":
        "مرفوض",
    "pending":
        "قيد الانتظار",
    "completed":
        "مكتمل",
    "cancelled":
        "ملغي",
    "An account with this email already exists.":
        "فيه حساب مسجل بالإيميل ده بالفعل.",
    "This username is already taken.":
        "اسم المستخدم ده محجوز.",
    "A password is required for a new doctor account.":
        "لازم كلمة سر لحساب الدكتور الجديد.",
    # --- form labels, help texts and flash messages (full sweep) ---
    "Letters, digits and @/./+/-/_ only.":
        "حروف وأرقام و@/./+/-/_ بس.",
    "At least 8 characters, not a common password.":
        "٨ حروف على الأقل، ومش كلمة سر شائعة.",
    "Start time":
        "وقت البداية",
    "End time":
        "وقت النهاية",
    "Qualification":
        "المؤهل",
    "e.g. MD, PhD - Cairo University":
        "مثال: بكالوريوس طب - جامعة القاهرة",
    "Years experience":
        "سنين الخبرة",
    "Bio":
        "نبذة",
    "Consultation fee":
        "رسوم الاستشارة",
    "Clinic or department name":
        "اسم العيادة أو القسم",
    "Photo":
        "الصورة",
    "Is available":
        "متاح للحجز",
    "Is active":
        "مفعّل",
    "Uncheck to hide the doctor from booking (on leave, etc.)":
        "شيل العلامة عشان الدكتور يختفي من الحجز (أجازة أو غياب).",
    "Account email":
        "إيميل الحساب",
    "Used to sign in and to receive notifications.":
        "بيستخدم في الدخول واستقبال الإشعارات.",
    "Required for a new doctor. Leave empty to keep the current password.":
        "مطلوب لدكتور جديد. سيبه فاضي لو عايز تحتفظ بكلمة السر الحالية.",
    "Name en":
        "الاسم بالإنجليزي",
    "Name ar":
        "الاسم بالعربي",
    "Slug":
        "المعرّف",
    "Description en":
        "الوصف بالإنجليزي",
    "Description ar":
        "الوصف بالعربي",
    "Font Awesome class, e.g. fa-heart-pulse":
        "كلاس Font Awesome، مثال fa-heart-pulse",
    "Day of week":
        "يوم الأسبوع",
    "Slot duration":
        "مدة الموعد",
    "Length of one appointment in minutes":
        "طول الموعد بالدقايق",
    "Maximum appointments in this working window":
        "أقصى عدد مواعيد في الفترة دي",
    "Start date":
        "تاريخ البداية",
    "End date":
        "تاريخ النهاية",
    "Kind":
        "النوع",
    # --- flash messages ---
    "Wrong username or password. %(n)s attempt(s) left before a temporary lock.":
        "اسم المستخدم أو كلمة السر غلط. فاضل %(n)s محاولة قبل القفل المؤقت.",
    "Appointment #%(pk)s is now %(what)s.":
        "الموعد #%(pk)s بقى %(what)s.",
    "Account %(who)s is now %(state)s.":
        "الحساب %(who)s بقى %(state)s.",
    "%(what)s saved.":
        "تم حفظ %(what)s.",
    "%(what)s updated.":
        "تم تحديث %(what)s.",
    "Deleted: %(what)s":
        "تم الحذف: %(what)s",
    "active":
        "مفعّل",
    "disabled":
        "موقوف",
    # --- lab result headings ---
    "Lab result - the vulnerable version":
        "نتيجة المعمل - النسخة الضعيفة",
    "Lab result - the safe version":
        "نتيجة المعمل - النسخة الآمنة",
    # --- model names shown in the activity log ---
    "Appointment":
        "موعد",
    "Doctor profile":
        "ملف دكتور",
    "Patient profile":
        "ملف مريض",
    "Specialty":
        "تخصص",
    "Doctor schedule":
        "جدول دكتور",
    "Doctor time off":
        "إجازة دكتور",
    "Holiday":
        "عطلة",
    "Contact message":
        "رسالة تواصل",
    "Audit log entry":
        "سجل نشاط",
    # --- login card, appointment detail, doctor fee, lab headings ---
    "Sign in to %(name)s":
        "تسجيل الدخول إلى %(name)s",
    "After 5 wrong attempts the account is locked for a few minutes.":
        "بعد ٥ محاولات غلط الحساب بيتقفل كام دقيقة.",
    "Appointment #%(pk)s":
        "الموعد #%(pk)s",
    "Created %(when)s":
        "اتعمل في %(when)s",
    "Consultation fee: %(fee)s EGP":
        "رسوم الاستشارة: %(fee)s جنيه",
    "Lab result - %(mode)s endpoint":
        "نتيجة المعمل - النسخة %(mode)s",
    "Input:":
        "المدخل:",
    "Back to the lab":
        "رجوع للمعمل",
    "Query that ran":
        "الاستعلام اللي اتنفذ",
    # --- activity log page ---
    "%(counter)s entry. Every login, booking, admin change and blocked attempt is recorded here.":
        (
            "مفيش سجلات. كل دخول وحجز وتغيير إداري ومحاولة مرفوضة بيتسجل هنا.",
            "سجل واحد. كل دخول وحجز وتغيير إداري ومحاولة مرفوضة بيتسجل هنا.",
            "سجلين. كل دخول وحجز وتغيير إداري ومحاولة مرفوضة بيتسجل هنا.",
            "%(counter)s سجلات. كل دخول وحجز وتغيير إداري ومحاولة مرفوضة بيتسجل هنا.",
            "%(counter)s سجل. كل دخول وحجز وتغيير إداري ومحاولة مرفوضة بيتسجل هنا.",
            "%(counter)s سجل. كل دخول وحجز وتغيير إداري ومحاولة مرفوضة بيتسجل هنا.",
        ),
    "Action or description":
        "الإجراء أو الوصف",
    "Blocked access to %(url)s":
        "محاولة دخول مرفوضة على %(url)s",
    "User %(who)s tried to cancel appointment #%(pk)s of another user":
        "المستخدم %(who)s حاول يلغي الموعد #%(pk)s بتاع مستخدم تاني",
}
