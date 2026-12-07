# Content for "Current Affairs Explained - November 2026, Week 1 (1-9 Nov)"
# Markup used in strings:  [[text]] = yellow highlight (must memorise),  **text** = bold
# Source: AffairsCloud Weekly Content PDF, November 2026, 1st week. Background boxes are
# standard static GK added for beginners.

COVER = {
    "title": "Current Affairs - Explained Simply",
    "month": "NOVEMBER 2026",
    "week": "WEEK 1  |  1 - 9 November",
    "for": "For RBI Grade A  |  NABARD  |  SBI & IBPS PO",
    "quote": ("Arise, awake, and stop not till the goal is reached.", "Swami Vivekananda"),
}

HOW_TO_READ = [
    "This is not a copy of the original PDF. The original had about **95 news items**. "
    "We kept only the ones that banking exams actually ask about, and **deleted the rest** "
    "(they are listed at the very end, so you know nothing was lost by mistake).",
    "Every news item is written like a teacher would explain it to someone reading about it for the first time. "
    "Each card has the same parts, so your brain knows where to look:",
]

CARD_PARTS = [
    ("WHAT HAPPENED", "The news in plain, simple words. Read this first."),
    ("LET'S UNDERSTAND", "The background. Why does this exist? What do the hard words mean? Everyday examples."),
    ("SCHEME FILE", "For every government scheme: when it started, which ministry runs it, its aim and features."),
    ("ORGANISATION FILE", "Headquarters, year of setting up and the head of every important body in the news."),
    ("FACTS TO REMEMBER", "The exam points. Anything with a [[yellow highlight]] must be memorised."),
    ("EXAM ANGLE", "How the examiner can twist this into a question."),
]

# ---------------------------------------------------------------------------
# "Who is who" primer page
PRIMER_INTRO = (
    "Before the news, meet the main 'referees' of India's money world. Almost every banking news item "
    "is about one of them. Think of the economy as a cricket match: the players are banks, companies "
    "and people, and these bodies are the umpires who set and enforce the rules."
)
PRIMER = [
    ("RBI", "Reserve Bank of India", "Umpire of banks, money supply and foreign exchange. Prints notes, sets the repo rate.",
     "1 April 1935 (RBI Act, 1934); nationalised 1949", "Mumbai"),
    ("SEBI", "Securities and Exchange Board of India", "Umpire of the share market, mutual funds, bonds, REITs/InvITs.",
     "1988; got legal powers by SEBI Act, 1992", "Mumbai"),
    ("IRDAI", "Insurance Regulatory and Development Authority of India", "Umpire of insurance companies.",
     "1999 (IRDA Act, 1999)", "Hyderabad"),
    ("PFRDA", "Pension Fund Regulatory and Development Authority", "Umpire of pensions - runs the National Pension System (NPS).",
     "2003; statutory under PFRDA Act, 2013", "New Delhi"),
    ("NPCI", "National Payments Corporation of India", "Runs India's payment 'roads' - UPI, RuPay, IMPS, FASTag. Set up by RBI and Indian Banks' Association.",
     "2008 (not-for-profit company)", "Mumbai"),
    ("IFSCA", "International Financial Services Centres Authority", "Single umpire for all finance activity inside GIFT City (India's IFSC).",
     "27 April 2020 (IFSCA Act, 2019)", "GIFT City, Gandhinagar"),
    ("CCI", "Competition Commission of India", "Stops companies from becoming monopolies; approves big mergers.",
     "2003 (Competition Act, 2002)", "New Delhi"),
    ("CBIC", "Central Board of Indirect Taxes and Customs", "Collects GST and customs duty for the Centre (under Dept. of Revenue, Finance Ministry).",
     "Renamed from CBEC in 2018", "New Delhi"),
]

# ---------------------------------------------------------------------------
# Sections. Each item: title, tag ("MUST" or "GOOD"), what, understand (list of paras),
# optional terms [(term, meaning)], optional scheme [(label, value)], optional org [(label, value)],
# facts (list), exam (string)

SECTIONS = []

# ============================== A. BANKING & FINANCE ==============================
SECTIONS.append({
    "key": "A",
    "name": "Banking & Finance",
    "subtitle": "The most important section for you. Read every card here twice.",
    "quote": ("Success is the sum of small efforts, repeated day in and day out.", "Robert Collier"),
    "items": [
    {
        "title": "Government forms a High-Level Committee on Banking for 'Viksit Bharat'",
        "tag": "MUST",
        "what": "The Finance Ministry has set up a committee to study India's entire banking system and suggest "
                "how to make it strong enough for a developed India by 2047. It is headed by **Suresh N. Patel**, "
                "former Central Vigilance Commissioner (CVC), and must report within **six months**.",
        "understand": [
            "Every few decades India asks experts to look at its banks with fresh eyes. Famous examples: the "
            "**Narasimham Committee (1991 and 1998)**, which started modern banking reforms, and the **P.J. Nayak "
            "Committee (2014)** on governance of bank boards. This new committee is the latest in that line.",
            "'Viksit Bharat 2047' is the government's goal of making India a developed country by its 100th year "
            "of independence (15 August 2047). A developed economy needs much bigger, stronger banks - today no "
            "Indian bank is in the world's top 40 by size.",
            "The committee will check the laws and rules for all kinds of banks - including **Regional Rural Banks "
            "(RRBs)** and **cooperative banks** - and suggest structural, institutional, regulatory and legislative "
            "(law) changes.",
        ],
        "terms": [
            ("CVC", "Central Vigilance Commission - the anti-corruption watchdog for central government offices and public sector banks. Set up 1964 (Santhanam Committee); statutory since 2003."),
            ("RRB", "Regional Rural Bank - small banks for villages, set up in 1975 (RRB Act 1976). Owned by Centre 50% : Sponsor bank 35% : State 15%."),
        ],
        "facts": [
            "Formed by: [[Ministry of Finance]]",
            "Chair: [[Suresh N. Patel]], former CVC",
            "Tenure: [[6 months]]",
            "Members: Shirish Chandra Murmu, Padmaja Chunduru, N. S. Vishwanathan (former RBI Deputy Governor)",
            "Member Secretary: Joint Secretary (Banking), Department of Financial Services (DFS)",
        ],
        "exam": "Q: 'Who chairs the High-Level Committee on Banking for Viksit Bharat?' Also expect a match-the-committee question (Narasimham / Nayak / Patel).",
    },
    {
        "title": "RBI sets up TCCFM for financial markets; makes reporting easier for small service exporters",
        "tag": "MUST",
        "what": "RBI created a new advisory group called the **Technical Consultative Committee for Financial Markets "
                "(TCCFM)**, chaired by **Deputy Governor Rohit Jain**. It will talk to market players about money markets, "
                "government securities, foreign exchange and derivatives. RBI also reduced paperwork for people who "
                "export or import small amounts of services.",
        "understand": [
            "RBI does not only regulate banks - it also runs some financial **markets**. For example, when the government "
            "borrows by selling bonds (G-Secs), RBI manages it. When the rupee moves against the dollar, RBI watches the "
            "forex market. A 'consultative committee' is simply a group where RBI listens to experts from these markets "
            "before making rules - like a school principal consulting senior teachers.",
            "**Money market** = borrowing and lending for very short periods (one day to one year). "
            "**G-Secs** = loans taken by the government from the public. **Derivatives** = contracts whose value depends on "
            "something else (like a future price of the dollar).",
            "Second part: Under **FEMA (Foreign Exchange Management Act, 1999)**, exporters must report their foreign "
            "earnings to RBI. RBI amended the FEMA (Export and Import of Goods and Services) Regulations, 2026 so that small "
            "service exporters (for example, a freelancer earning in dollars) have less reporting work. This is effective "
            "**retrospectively from 1 October 2026** (retrospective = applies to a past date).",
        ],
        "terms": [
            ("EDF", "Export Declaration Form - a form exporters file. Now exempted for service export receipts up to Rs 10 lakh."),
            ("IDPMS", "Import Data Processing and Monitoring System - RBI's system to track import payments."),
        ],
        "facts": [
            "New body: [[TCCFM]], chaired by [[Deputy Governor Rohit Jain]]",
            "Covers: money market, G-Secs, forex, derivatives",
            "EDF exemption: service export receipts up to [[Rs 10 lakh]]",
            "FEMA easing effective: [[1 October 2026]] (retrospective)",
            "Members include Ananth Narayan, Ridham Desai, Neeraj Gambhir and others",
        ],
        "exam": "RBI Grade A loves 'Who chairs which RBI committee'. Also remember: FEMA 1999 replaced FERA 1973.",
    },
    {
        "title": "NPCI launches its 4th wholly-owned subsidiary 'NTSL'",
        "tag": "MUST",
        "what": "NPCI created a new company called **NPCI Tech Solutions Limited (NTSL)** to work on new technology like "
                "AI and blockchain. **Vishal Kanvaty** is its MD & CEO. It is NPCI's **4th** fully-owned subsidiary.",
        "understand": [
            "A **subsidiary** is a 'child company' owned by a 'parent company'. 'Wholly-owned' means the parent owns 100%. "
            "Big organisations make subsidiaries so that each one can focus on one job - like a school opening a separate "
            "sports academy.",
            "NPCI's family now looks like this:",
            "1. **NIPL** - NPCI International Payments Ltd: takes UPI and RuPay abroad (UPI now works in UAE, Singapore, France etc.).<br/>"
            "2. **NBBL** - NPCI Bharat BillPay Ltd: runs Bharat Bill Payment System (electricity, gas bills).<br/>"
            "3. **NBSL** - NPCI BHIM Services Ltd: runs the BHIM UPI app.<br/>"
            "4. **NTSL** - NPCI Tech Solutions Ltd: new - AI, blockchain, digital financial infrastructure, Global Capability Centres (GCC).",
        ],
        "org": [
            ("NPCI", "Set up 2008 by RBI + Indian Banks' Association; HQ Mumbai; not-for-profit (Section 8) company"),
            ("UPI", "Launched 11 April 2016; India's most used digital payment method"),
        ],
        "facts": [
            "New subsidiary: [[NPCI Tech Solutions Ltd (NTSL)]] - the [[4th]] wholly-owned subsidiary",
            "MD & CEO: [[Vishal Kanvaty]]",
            "Other three: [[NIPL, NBBL, NBSL]]",
        ],
        "exam": "Q: 'Which of the following is NOT a subsidiary of NPCI?' - learn all four names.",
    },
    {
        "title": "SEBI: KYC review for foreign investors now every 8 years instead of 3",
        "tag": "MUST",
        "what": "Foreign investors who buy Indian shares (FPIs) must re-check their identity documents (KYC) regularly. "
                "SEBI has made this less frequent: from **3 years to 8 years**, and from **1 year to 2 years** for some "
                "others. New rules apply from **1 December 2026**.",
        "understand": [
            "**KYC (Know Your Customer)** - when you open a bank account you show Aadhaar/PAN. That is KYC. Financial firms "
            "must also repeat it from time to time to make sure the details are still correct.",
            "**FPI (Foreign Portfolio Investor)** - a foreign fund (say, an American pension fund) that buys shares and bonds "
            "of Indian companies, but less than 10% of any one company. (10% or more counts as FDI - Foreign Direct "
            "Investment.) FPIs are governed by **SEBI (FPI) Regulations, 2019**.",
            "Why ease it? Repeating KYC very often is costly and annoying for big, well-regulated foreign funds. Fewer "
            "checks = 'Ease of Doing Business' = more foreign money coming into India.",
        ],
        "facts": [
            "KYC review: [[3 years -> 8 years]] (specified Category I and regulated Category II FPIs)",
            "Annual review: [[1 year -> 2 years]] for specified FPIs",
            "Effective: [[1 December 2026]]",
            "SWAGAT-FI FPIs keep their existing 10-year cycle",
            "FPI vs FDI line: [[10%]] of a company's shares",
        ],
        "exam": "Statement-type question: 'SEBI extended FPI KYC review to ___ years.' Also the FPI/FDI 10% rule is a favourite.",
    },
    {
        "title": "SEBI allows REITs and InvITs to issue Depository Receipts at GIFT City",
        "tag": "MUST",
        "what": "SEBI now allows REITs and InvITs to raise money from foreign investors by issuing **Depository Receipts "
                "(DRs)** listed on exchanges in **GIFT City, Gujarat**. It also cut the 'cooling-off' gap between two "
                "Offers for Sale (OFS) from **12 weeks to 8 weeks** for illiquid privately listed InvITs.",
        "understand": [
            "**REIT (Real Estate Investment Trust)** - think of it as a mutual fund for buildings. Many people put in small "
            "amounts; the trust buys office buildings or malls and shares the rent with investors.",
            "**InvIT (Infrastructure Investment Trust)** - the same idea for roads, power lines, pipelines. Investors share the "
            "toll or usage income. Both are regulated by SEBI (regulations of 2014).",
            "**Depository Receipt (DR)** - a certificate traded abroad that represents units of an Indian entity. "
            "American DR = ADR, Global DR = GDR. It lets foreigners invest without coming to the Indian market directly.",
            "**GIFT City** (Gujarat International Finance Tec-City, Gandhinagar) is India's first **IFSC** - a special zone "
            "treated like 'abroad' for finance, so foreign money can flow in easily.",
        ],
        "facts": [
            "DRs listed at [[GIFT City]] on [[India INX]] and [[NSE IX]]",
            "Needs approval of [[75%]] of unitholder votes; Indian residents cannot buy these DRs",
            "OFS cooling-off: [[12 weeks -> 8 weeks]] (illiquid privately listed InvITs)",
        ],
        "exam": "Definitions of REIT, InvIT and DR are frequently asked in RBI Grade A Phase II (Finance).",
    },
    {
        "title": "SEBI panel to help startups list on the stock market; NRIs can do KYC from abroad",
        "tag": "GOOD",
        "what": "SEBI formed an **18-member Working Group** to review the **Innovators Growth Platform (IGP)** - a special "
                "section of the stock exchange for startups. SEBI also allowed **NRIs, OCIs and foreigners** to complete "
                "KYC digitally from abroad (from **3 December 2026**).",
        "understand": [
            "Startups often lose money in early years, so they cannot meet normal stock-exchange listing rules. The **IGP** "
            "(created in 2019, earlier called Institutional Trading Platform) gives them a lighter route to list. The group "
            "will see how to make it work better for **deep-tech** firms (AI, space, semiconductors).",
            "Earlier an NRI often had to visit India for in-person verification. Now they can do it online if they live in a "
            "**FATF-compliant** country (FATF = global anti-money-laundering watchdog, Paris).",
        ],
        "facts": [
            "Working Group: [[18 members]]; co-chairs [[Srini Srinivasan]] (IVCA) and Prashanth Prakash (Accel)",
            "Rules reviewed: SEBI ICDR Regulations, 2018",
            "Remote KYC for NRIs/OCIs/foreigners from [[3 December 2026]]",
        ],
        "exam": "Know what IGP is and that FATF is headquartered in Paris.",
    },
    {
        "title": "IRDAI: four-layer motor insurance policy from 15 December 2026",
        "tag": "MUST",
        "what": "IRDAI has told general insurance companies to sell motor insurance for private cars and two-wheelers in a "
                "clear **four-layer structure** from **15 December 2026**, linked to **Bima Sugam**. It also tightened rules "
                "on ESOP shares in insurers and cut the share-transfer approval fee.",
        "understand": [
            "Motor insurance confuses many people - what exactly is covered? IRDAI is splitting it into four clear layers, "
            "like a thali with four separate bowls:",
            "1. **Third-party liability** - damage you cause to someone else (this one is compulsory by law, Motor Vehicles Act 1988).<br/>"
            "2. **Occupant liability** - injury to people sitting in your vehicle.<br/>"
            "3. **Personal accident** - cover for the owner-driver.<br/>"
            "4. **Own damage** - repair of your own vehicle.",
            "**Bima Sugam** is IRDAI's one-stop online marketplace where you can buy, renew and claim any insurance - like "
            "UPI, but for insurance.",
            "**ESOP (Employee Stock Option Plan)** - a company gives its employees shares. IRDAI now needs prior approval if this "
            "takes an employee's holding beyond 5%, 10%, 25%, 50% or 75%.",
        ],
        "org": [("IRDAI", "Set up 1999 (IRDA Act 1999); HQ Hyderabad; motto: 'Insurance for All by 2047'")],
        "facts": [
            "Four layers from [[15 December 2026]]",
            "Integrated with [[Bima Sugam]]",
            "Share-transfer approval fee: [[Rs 50 lakh -> Rs 10 lakh]]",
        ],
        "exam": "Q: 'Which motor insurance cover is mandatory in India?' Answer: Third-party.",
    },
    {
        "title": "PFRDA changes how NPS schemes are named (from 1 December 2026)",
        "tag": "GOOD",
        "what": "Every NPS scheme name will now have three parts: **Pension Fund short name + 'NPS' + a unique scheme name**. "
                "Tier II schemes must end with '**Tier II**'. The old A-to-E category codes are removed.",
        "understand": [
            "**NPS (National Pension System)** - you put a little money every month while working; it is invested by "
            "'pension fund managers' (like SBI Pension Fund, HDFC Pension Fund) and gives you a pension after retirement.",
            "**Tier I vs Tier II**: Tier I is the main pension account - money is locked till 60 and has tax benefits. "
            "Tier II is an optional savings account - you can withdraw anytime. Clear names stop people from mixing them up.",
            "**PoP (Point of Presence)** - banks and apps where you can open an NPS account.",
        ],
        "scheme": [
            ("Launched", "1 January 2004 for new central govt employees; opened to all citizens in 2009"),
            ("Regulator", "PFRDA (HQ New Delhi)"),
            ("Who can join", "Indian citizens aged 18 - 70"),
            ("Two accounts", "Tier I (pension, locked) and Tier II (voluntary, withdrawable)"),
            ("Related", "Unified Pension Scheme (UPS) for central govt staff from 1 April 2025; NPS Vatsalya for children (2024)"),
        ],
        "facts": [
            "New name format: [[PF abbreviation + NPS + unique scheme name]]",
            "Tier II must carry suffix [[‘Tier II’]]",
            "Effective [[1 December 2026]]",
        ],
        "exam": "NPS basics (launch year, age limit, Tier I/II) are asked far more than this specific change.",
    },
    {
        "title": "Razorpay gets final Payment Service Provider licence from IFSCA",
        "tag": "GOOD",
        "what": "Fintech company **Razorpay** received the final **PSP licence** from **IFSCA** to work from **GIFT City**, "
                "mainly for cross-border payments. It had got in-principle approval in April 2026.",
        "understand": [
            "A **Payment Service Provider** helps businesses accept payments (cards, UPI, foreign transfers). Getting a licence "
            "in GIFT City lets Razorpay handle money moving between India and other countries more easily.",
            "Licences usually come in two steps: first 'in-principle' (a 'yes, you may prepare'), then 'final' (start work).",
        ],
        "org": [("IFSCA", "Set up 27 April 2020 under IFSCA Act 2019; HQ GIFT City, Gandhinagar; unified regulator for IFSCs")],
        "facts": [
            "Licence by [[IFSCA]] to [[Razorpay]]",
            "Banking partners: RBL Bank and ICICI Bank",
        ],
        "exam": "Q: 'Which body regulates financial services in GIFT City?' - IFSCA.",
    },
    {
        "title": "Quick bites from payments & markets",
        "tag": "GOOD",
        "bites": [
            "**Fibe** (formerly EarlySalary) got **TPAP** approval from **NPCI** to offer UPI on its own app. "
            "*TPAP = Third-Party Application Provider* - an app like PhonePe or Google Pay that is not a bank but offers UPI through a partner bank.",
            "**Upstox** got SEBI approval as an **Online Bond Platform Provider (OBPP)** - it can sell corporate bonds directly to "
            "investors (minimum Rs 1,000). *A bond = a loan you give to a company that pays you fixed interest.* SEBI made OBPP "
            "rules in 2022.",
            "**SEBI signed an MoU with BHASHINI** (Digital India's language-translation platform, launched July 2022) to give investor "
            "education in Indian languages.",
        ],
        "exam": "TPAP and OBPP full forms are typical one-liners.",
    },
    {
        "title": "ADB approves USD 139.55 million loan for Puducherry",
        "tag": "GOOD",
        "what": "The **Asian Development Bank** approved a **USD 139.55 million** loan for the **Puducherry Integrated Urban "
                "Livability Improvement Project** - water supply, sewerage and sanitation. It is ADB's **first project in Puducherry**.",
        "understand": [
            "ADB is like a bank for countries in Asia. Instead of lending to people, it lends to governments for big "
            "development projects at low interest. India is a founding member and one of ADB's biggest borrowers.",
        ],
        "org": [
            ("ADB", "Set up 1966; HQ Manila (Mandaluyong), Philippines; 69 members; President: Masato Kanda (Japan) - ADB presidents are traditionally Japanese"),
        ],
        "facts": [
            "Loan: [[USD 139.55 million]] - ADB's [[first]] engagement in UT of Puducherry",
            "Builds 270 km sewerage network; benefits over 3.2 lakh people",
        ],
        "exam": "ADB HQ (Manila) and year (1966) are evergreen static GK.",
    },
    {
        "title": "CCI approves Kotak Mahindra Bank buying Deutsche Bank's Indian retail business",
        "tag": "MUST",
        "what": "The **Competition Commission of India** approved **Kotak Mahindra Bank** taking over the retail banking, private "
                "banking and wealth management business of Germany's **Deutsche Bank AG** in India, through a **slump sale**.",
        "understand": [
            "When one company buys another big business, CCI checks that the deal will not kill competition (for example, "
            "one bank becoming so big that customers have no choice). This is called approving a 'combination'.",
            "**Slump sale** - buying the whole business as a running package (customers, staff, branches, loans together) for "
            "one lump-sum price, instead of pricing each asset separately. Like buying a running restaurant with its cook, "
            "tables and customers, instead of buying chairs and stoves one by one.",
        ],
        "org": [
            ("CCI", "Set up 2003 under Competition Act 2002 (replaced MRTP Act 1969); HQ New Delhi"),
            ("Kotak Mahindra Bank", "HQ Mumbai; in 2003 became the first NBFC in India to convert into a bank"),
            ("Deutsche Bank", "HQ Frankfurt, Germany"),
        ],
        "facts": [
            "Buyer: [[Kotak Mahindra Bank]]; Seller: [[Deutsche Bank AG]] (India retail & wealth business)",
            "Structure: [[slump sale on a going-concern basis]]",
            "CCI also cleared 5 other deals, incl. Sapphire Foods-Devyani merger and Prosus (MIH Payments) stake in Navi",
        ],
        "exam": "Expect 'meaning of slump sale' or 'CCI established under which Act?'",
    },
    {
        "title": "GST changes from Finance Act 2026 come into force on 1 November 2026",
        "tag": "MUST",
        "what": "**CBIC** notified that GST changes made by the **Finance Act, 2026** start from **1 November 2026**. They are about "
                "discounts given after a sale, and faster (provisional) refunds for businesses stuck with the **inverted duty structure**.",
        "understand": [
            "**GST (Goods and Services Tax)** is the single tax on goods and services that replaced many old taxes (VAT, excise, "
            "service tax). Launched **1 July 2017**, through the **101st Constitutional Amendment Act, 2016**. Decisions are "
            "taken by the **GST Council**, chaired by the Union Finance Minister.",
            "**Inverted duty structure** - when the tax on raw material is HIGHER than the tax on the finished product. Example: "
            "a shoe maker pays 12% on leather but sells shoes at 5%. He paid more tax than he collects, so the government owes him "
            "a refund. Waiting long for that refund blocks his cash. Now he can get up to **90%** of it quickly as a "
            "**provisional refund** (a temporary refund paid first, checked later).",
            "**Post-sale discount** - a discount given after the bill is made (e.g. year-end bonus discount to a dealer). The new "
            "rules make it clear how GST is adjusted for it through credit notes.",
        ],
        "org": [("CBIC", "Statutory body under Department of Revenue, Ministry of Finance; HQ New Delhi")],
        "facts": [
            "Effective date: [[1 November 2026]]",
            "Provisional refund: up to [[90%]] of eligible amount (inverted duty)",
            "Rs 1,000 minimum threshold for export refunds removed",
            "GST launched [[1 July 2017]] - [[101st]] Amendment",
        ],
        "exam": "Inverted duty structure is a classic ESI/Finance concept question.",
    },
    {
        "title": "Rs 250 commemorative coin on Muthuswami Dikshitar",
        "tag": "GOOD",
        "what": "Finance Minister **Nirmala Sitharaman** released a **Rs 250 coin** to mark the **250th birth anniversary** of "
                "Carnatic music composer **Muthuswami Dikshitar**, at IIT-BHU, Varanasi.",
        "understand": [
            "Banking exam trap: **Coins are issued by the Government of India, not RBI.** Under the **Coinage Act, 2011**, the "
            "government mints coins (at 4 mints: Mumbai, Kolkata, Hyderabad, Noida); RBI only distributes them. RBI issues "
            "**notes** (except the Rs 1 note, which the Finance Ministry issues).",
            "Commemorative coins honour a person or event and are mostly kept as souvenirs, not used in shops.",
        ],
        "facts": [
            "Coin: [[Rs 250]], 35 grams, 44 mm",
            "Honours [[Muthuswami Dikshitar]] - one of the 'Trinity of Carnatic music' (with Tyagaraja and Syama Sastri)",
        ],
        "exam": "Q: 'Who issues coins in India?' - Government of India (Coinage Act 2011).",
    },
    ],
})

# ============================== B. ECONOMY & GOVERNMENT SCHEMES ==============================
SECTIONS.append({
    "key": "B",
    "name": "Economy, Government Schemes & Reports",
    "subtitle": "Schemes come with a Scheme File - the background examiners love to ask.",
    "quote": ("It always seems impossible until it's done.", "Nelson Mandela"),
    "items": [
    {
        "title": "World Bank: India's extreme poverty fell from 27.1% to 2.6% in 12 years",
        "tag": "MUST",
        "what": "The World Bank's **'India Poverty and Equity Brief: October 2026'** says India's **extreme poverty** fell from "
                "**27.1% (2011) to 2.6% (2023)** - one of the fastest falls in the world. About **496 million** people "
                "rose above the USD 4.20-a-day line.",
        "understand": [
            "How do we measure 'poor'? The World Bank draws a **poverty line** - a minimum daily spending amount. In 2025 it "
            "updated the lines using **2021 PPP** prices:",
            "- **Extreme poverty line: USD 3.00 per person per day**<br/>"
            "- **Lower-middle-income line: USD 4.20 per day**",
            "**PPP (Purchasing Power Parity)** - USD 3 is not converted at the market exchange rate. It means 'the amount of "
            "rupees that buys in India what USD 3 buys in the USA'. A haircut costs much less in India, so PPP adjusts for that.",
            "Why did poverty fall? The report credits higher consumption, more jobs, and social transfers like **free food grains** "
            "(PM Garib Kalyan Anna Yojana).",
        ],
        "org": [("World Bank", "Set up 1944 at the Bretton Woods Conference (with IMF); HQ Washington DC; President: Ajay Banga")],
        "facts": [
            "Extreme poverty: [[27.1% (2011) -> 2.6% (2023)]]",
            "Extreme poverty line: [[USD 3.00/day (2021 PPP)]]",
            "Below USD 4.20 line: [[57.7% -> 16.1%]]",
            "[[496 million]] people moved above USD 4.20 line",
            "Projection at USD 4.20 line: 14.2% (2026) -> 12.1% (2028)",
        ],
        "exam": "Numbers question - learn the highlighted figures and the USD 3.00 line.",
    },
    {
        "title": "Cabinet approves VISTAR scheme (Rs 4,371.10 crore) to modernise India's statistics",
        "tag": "MUST",
        "what": "The Union Cabinet approved **VISTAR (Viksit Bharat Initiative for Statistical Transformation, Analytics & "
                "Research)** with **Rs 4,371.10 crore** for **FY27 to FY31**, to make India's data system modern and fast. "
                "It includes the **8th Economic Census**.",
        "understand": [
            "Governments plan using numbers - GDP, inflation, jobs, factories. If the numbers are old or wrong, the plans go wrong. "
            "VISTAR funds better surveys, new indices and technology for **MoSPI** (Ministry of Statistics and Programme Implementation).",
            "**Economic Census** = counting every business establishment in India (shops, factories, workshops). "
            "Done 7 times so far; the 7th was in 2019-21.",
            "**Central Sector Scheme** = 100% paid and run by the Centre. (A **Centrally Sponsored Scheme** is shared by the Centre "
            "and states - see the Fast Track Courts card below.)",
        ],
        "scheme": [
            ("Full name", "Viksit Bharat Initiative for Statistical Transformation, Analytics & Research"),
            ("Type", "Central Sector Scheme"),
            ("Ministry", "MoSPI"),
            ("Outlay & period", "Rs 4,371.10 crore, FY27 - FY31 (matches 16th Finance Commission cycle)"),
            ("3 components", "Statistical operations; Support for Statistical Strengthening (SSS 2.0); 8th Economic Census"),
            ("New indices", "Index of Services Production; Index of Unincorporated Sector Enterprises"),
        ],
        "facts": [
            "Outlay [[Rs 4,371.10 crore]], approved [[4 November 2026]]",
            "Includes [[8th Economic Census]]; 59 surveys planned",
        ],
        "exam": "Full form of VISTAR + nodal ministry (MoSPI).",
    },
    {
        "title": "Cabinet approves Rs 14,500 crore VGF scheme for 92 GWh of energy storage",
        "tag": "MUST",
        "what": "The Cabinet approved **Viability Gap Funding (VGF)** of **Rs 14,500 crore (FY27-FY31)** to build **92 GWh** of "
                "grid-scale energy storage - big 'batteries' for the electricity grid.",
        "understand": [
            "Solar power is only produced in the daytime and wind power only when the wind blows. To supply electricity at night "
            "we must **store** energy. Two main ways: **Battery Energy Storage Systems (BESS)** - giant batteries; and "
            "**Pumped Storage Projects (PSP)** - pump water uphill when power is cheap, let it flow down through turbines when power is needed.",
            "**Viability Gap Funding** - some projects are useful but not profitable enough for private companies. The government "
            "pays the 'gap' (a one-time grant) so the project becomes viable. Example: a project needs Rs 100 to build but can only "
            "earn back Rs 70 - the government gives the missing Rs 30.",
            "**GWh (gigawatt-hour)** measures stored energy. 1 GWh = 10 lakh 'units' (kWh) of electricity. A home using "
            "10 units a day could be run for a whole day by 1 GWh shared among 1 lakh such homes.",
            "Same Cabinet also approved a **Rs 2,814 crore Capex Support Scheme** to set up processing plants for the critical "
            "minerals **lithium (Li) and nickel (Ni)** - used in batteries.",
        ],
        "facts": [
            "VGF outlay: [[Rs 14,500 crore]], FY27 - FY31",
            "Target: [[92 GWh]] = 60 GWh pumped storage + 30 GWh BESS + 2 GWh other",
            "Expected investment: Rs 97,600 crore",
            "Critical minerals capex scheme: [[Rs 2,814 crore]] for Li and Ni processing",
        ],
        "exam": "Meaning of VGF is a common ESI question.",
    },
    {
        "title": "Annual Survey of Industries 2024-25: five states give over 54% of manufacturing value",
        "tag": "GOOD",
        "what": "**MoSPI** released the **Annual Survey of Industries (ASI) 2024-25**. **Maharashtra, Gujarat, Tamil Nadu, Karnataka "
                "and Uttar Pradesh** together produce **over 54%** of India's manufacturing GVA. Manufacturing GVA grew **9.59%**.",
        "understand": [
            "**ASI** is the main yearly survey of India's registered factories - how many there are, how many people they employ, "
            "and how much value they add.",
            "**GVA (Gross Value Added)** = value of output minus cost of inputs. A baker sells bread for Rs 100 and spent Rs 60 "
            "on flour and gas - his GVA is Rs 40. GDP = GVA + taxes on products - subsidies on products.",
        ],
        "facts": [
            "Top 5 states: [[Maharashtra, Gujarat, TN, Karnataka, UP]] - [[over 54%]] of manufacturing GVA",
            "Manufacturing GVA growth FY25: [[9.59%]]",
        ],
        "exam": "GVA vs GDP is a definite ESI concept.",
    },
    {
        "title": "PM-KISAN 24th instalment released (during PM's Gujarat visit)",
        "tag": "MUST",
        "what": "During his Gujarat visit (30-31 October 2026), PM Modi released the **24th instalment of PM-KISAN** - over "
                "**Rs 18,690 crore** to about **9.34 crore farmers**. He also inaugurated the Rs 325 crore **Bharat Bovine "
                "Breeding and Research Centre** at Banaskantha (built by Banas Dairy with NDDB).",
        "understand": [
            "Small farmers need cash for seeds and fertiliser before every season. PM-KISAN sends money straight into their bank "
            "accounts - no middleman. This method is called **DBT (Direct Benefit Transfer)**.",
        ],
        "scheme": [
            ("Full name", "Pradhan Mantri Kisan Samman Nidhi"),
            ("Launched", "24 February 2019 at Gorakhpur, UP (effective from 1 December 2018)"),
            ("Ministry", "Ministry of Agriculture & Farmers Welfare"),
            ("Type", "Central Sector Scheme - 100% central funding"),
            ("Benefit", "Rs 6,000 a year in 3 instalments of Rs 2,000, by DBT"),
            ("Who", "All landholding farmer families (with exclusions like income-tax payers, govt employees)"),
        ],
        "facts": [
            "Instalment number: [[24th]]",
            "Amount: [[over Rs 18,690 crore]] to [[9.34 crore]] farmers",
            "Scheme benefit: [[Rs 6,000/year in 3 x Rs 2,000]]",
        ],
        "exam": "Instalment number + launch date are asked every year.",
    },
    {
        "title": "EPFO celebrates its 74th Foundation Day",
        "tag": "GOOD",
        "what": "Labour Minister **Dr Mansukh Mandaviya** inaugurated EPFO's **74th Foundation Day** on **1 November 2026** in "
                "New Delhi. New features: automatic settlement of inoperative PF accounts with balances up to **Rs 1,000**, and "
                "**EPFO services on WhatsApp**.",
        "understand": [
            "Every salaried person in a company with 20+ workers usually has a **PF (Provident Fund)** account: 12% of basic pay is "
            "cut from salary and the employer adds a matching share. It is a compulsory savings box for retirement. **EPFO** "
            "manages this money - one of the largest social security bodies in the world.",
            "An 'inoperative' account is one where no money has been added for a long time - people often forget old PF accounts "
            "when they change jobs.",
        ],
        "org": [("EPFO", "Set up under the Employees' Provident Funds and Miscellaneous Provisions Act, 1952; HQ New Delhi; under Ministry of Labour & Employment")],
        "facts": [
            "[[74th]] Foundation Day - [[1 November 2026]]",
            "Auto settlement for inoperative accounts up to [[Rs 1,000]]",
            "Bhavishya Nidhi Awards 2026 given",
        ],
        "exam": "EPF Act year (1952) and parent ministry.",
    },
    {
        "title": "National Social Security Boards set up for unorganised, gig and platform workers",
        "tag": "MUST",
        "what": "The Labour Ministry formed **two National Social Security Boards** - one for **unorganised workers** and one for "
                "**gig and platform workers** - under the **Code on Social Security, 2020**. Chair: **Union Minister Mansukh Mandaviya**; "
                "tenure **3 years**; must meet at least **3 times a year**.",
        "understand": [
            "**Unorganised worker** - works without a formal job contract or PF, e.g. a construction labourer or house help.",
            "**Gig worker** - works task-by-task, not on a fixed salary, e.g. a delivery rider paid per order. **Platform worker** - "
            "a gig worker who gets work through an app (Zomato, Swiggy, Uber).",
            "These workers had no pension, insurance or sick leave. The **Code on Social Security, 2020** (one of the **four "
            "Labour Codes**, which came into force in November 2025) for the first time legally recognised gig and platform workers. "
            "The Boards will recommend and monitor welfare schemes for them.",
        ],
        "scheme": [
            ("Law", "Code on Social Security, 2020 (merged 9 older labour laws)"),
            ("4 Labour Codes", "Wages (2019); Industrial Relations (2020); Social Security (2020); Occupational Safety, Health & Working Conditions (2020)"),
            ("e-Shram portal", "Launched Aug 2021 - national database to register unorganised workers"),
        ],
        "facts": [
            "[[2 boards]] under [[Code on Social Security, 2020]]",
            "Chair: [[Mansukh Mandaviya]]; Vice-Chair: Dr Chandra Bhushan Kumar (Secretary, MoLE)",
            "Tenure [[3 years]]; meets at least 3 times a year",
        ],
        "exam": "Names of the four Labour Codes and 'gig worker' definition.",
    },
    {
        "title": "Grievance Redressal Rules notified for the VB-G RAM G rural jobs scheme",
        "tag": "MUST",
        "what": "The Ministry of Rural Development notified the **VB-G RAM G Grievance Redressal Rules, 2026**. Complaints by "
                "rural workers will be heard at **Gram Panchayat, Block and District** level. Investigation must finish in "
                "**7 working days**, and the complaint must be resolved within **15 days**.",
        "understand": [
            "**VB-G RAM G** (Viksit Bharat - Guarantee for Rozgar and Ajeevika Mission (Gramin)) is the rural employment "
            "guarantee law of **2025**, which **replaced MGNREGA (2005)**. It promises rural households paid manual work on "
            "village projects (ponds, roads, etc.).",
            "A **grievance redressal** system is a complaint desk. Suppose a worker was not paid wages on time - where does he "
            "complain and how fast must he be answered? These rules fix that, with three levels (like a school: class teacher -> "
            "principal -> education officer).",
        ],
        "scheme": [
            ("Law", "VB-G RAM G Act, 2025 - replaced the Mahatma Gandhi NREGA, 2005"),
            ("Ministry", "Ministry of Rural Development"),
            ("Guarantee", "125 days of wage employment per rural household per year (MGNREGA gave 100 days)"),
            ("Aim", "Rural jobs + creating durable village assets, linked to Viksit Bharat 2047"),
        ],
        "facts": [
            "3 tiers: [[Gram Panchayat - Block - District]]",
            "Investigation [[7 working days]]; final resolution [[15 days]]",
        ],
        "exam": "Which Act replaced MGNREGA? and the guaranteed days of work.",
    },
    {
        "title": "Cabinet extends Fast Track Special Courts scheme till March 2031",
        "tag": "GOOD",
        "what": "The Cabinet approved continuing the **Fast Track Special Courts (FTSCs)** scheme, including exclusive **POCSO courts**, "
                "for 5 years (**1 April 2026 - 31 March 2031**) with **Rs 3,788.04 crore**. The Centre's share of **Rs 2,353.15 crore** "
                "comes from the **Nirbhaya Fund**. The Cabinet also gave the remaining 75% of **Agniveers** an extra two-year engagement.",
        "understand": [
            "Rape and child sexual abuse cases used to take years in normal courts. FTSCs only hear these cases so that victims get "
            "justice quickly.",
            "**POCSO** = Protection of Children from Sexual Offences Act, **2012**. **Nirbhaya Fund** = a fund set up in **2013** "
            "for women's safety projects.",
            "**Centrally Sponsored Scheme (CSS)** - Centre and states share the cost (here Centre Rs 2,353.15 cr, states Rs 1,434.89 cr).",
            "**Agnipath** (June 2022) recruits soldiers ('Agniveers') for 4 years; 25% are kept as regulars. Now the other 75% can "
            "get 2 more years, with a chance of regular enrolment after 6 years.",
        ],
        "scheme": [
            ("Started", "October 2019, under the Department of Justice (Ministry of Law & Justice)"),
            ("Target", "850 FTSCs including exclusive POCSO courts"),
            ("Type", "Centrally Sponsored Scheme funded via Nirbhaya Fund"),
        ],
        "facts": [
            "Outlay [[Rs 3,788.04 crore]] till [[31 March 2031]]",
            "Centre's share from [[Nirbhaya Fund]]",
        ],
        "exam": "CSS vs Central Sector Scheme difference.",
    },
    {
        "title": "Quick bites: other schemes in the news",
        "tag": "GOOD",
        "bites": [
            "**PM Vishwakarma** - MSME Ministry signed an MoU with **TRIFED** (Ministry of Tribal Affairs) to help tribal artisans "
            "registered under PM Vishwakarma sell via **Tribes India**. *Scheme file:* launched **17 September 2023**; for "
            "**18 traditional trades** (carpenter, potter, tailor, etc.); collateral-free loans **Rs 1 lakh + Rs 2 lakh at 5%**, "
            "toolkit help of Rs 15,000 and skill training.",
            "**IndiaAI Mission** (MeitY) released three home-grown AI foundation models - **EKA-1** (26.3 billion parameters, "
            "all 22 scheduled languages), **Dhir 2B** and **Dhir 5B**. *Scheme file:* IndiaAI Mission approved **March 2024** "
            "with about **Rs 10,372 crore**.",
            "**Critical minerals** - NITI Aayog signed a Statement of Intent with **TEXMiN** (IIT-ISM Dhanbad). *Background:* "
            "**National Critical Mineral Mission** launched January 2025 to secure lithium, cobalt, rare earths, etc.",
            "**Bharatiya Vayuyan Niyam, 2026** will replace the **Aircraft Rules, 1937** from **1 January 2027**; airlines must "
            "show the full ticket price breakup. (Parent law: Bharatiya Vayuyan Adhiniyam, 2024, which replaced the Aircraft Act, 1934.)",
            "**Delhi-Guwahati bullet train corridor** (~1,500 km, via Siliguri) approved. India's first bullet train is "
            "Mumbai-Ahmedabad (508 km, with Japan's help).",
        ],
        "exam": "PM Vishwakarma numbers (18 trades, 5% interest) are asked often.",
    },
    ],
})

# ============================== C. INTERNATIONAL ==============================
SECTIONS.append({
    "key": "C",
    "name": "International Affairs & Organisations",
    "subtitle": "Every organisation comes with its HQ and founding year.",
    "quote": ("You have to dream before your dreams can come true.", "A. P. J. Abdul Kalam"),
    "items": [
    {
        "title": "Bahamas joins the International Solar Alliance as 116th member; India hosts BRES 2026",
        "tag": "MUST",
        "what": "The **Bahamas** became the **116th member** of the **International Solar Alliance (ISA)** during the **9th ISA "
                "Assembly** in New Delhi. Alongside, India held the **1st Bharat Renewable Energy Summit (BRES) & Expo 2026** "
                "(theme '**Invest. Innovate. Inspire**') at Bharat Mandapam.",
        "understand": [
            "The ISA is a club of sunny countries that want to use more solar power. It was **India's idea** - launched by India "
            "and France at the Paris climate summit (COP21) in 2015. It is the first international body to have its HQ in India.",
        ],
        "org": [("ISA", "Launched 30 Nov 2015 at COP21, Paris, by India & France; HQ Gurugram (Haryana); Director-General: Ashish Khanna")],
        "facts": [
            "Bahamas = [[116th]] member of ISA",
            "[[9th]] ISA Assembly, New Delhi",
            "BRES 2026 = [[1st edition]]; theme [[‘Invest. Innovate. Inspire’]]",
        ],
        "exam": "ISA HQ (Gurugram) and founders (India + France) are asked every year.",
    },
    {
        "title": "COP17 to the Convention on Biological Diversity held in Yerevan, Armenia",
        "tag": "MUST",
        "what": "The **17th Conference of Parties (COP17)** to the UN **Convention on Biological Diversity (CBD)** was held in "
                "**Yerevan, Armenia** (19-31 October 2026), theme '**Taking Action for Nature**'. It adopted the 'Yerevan Pathway' "
                "and ~50 decisions. **COP18 will be in Quito, Ecuador (2028)**.",
        "understand": [
            "**Biodiversity** = the variety of all living things - plants, animals, insects. The **CBD** is the world treaty to "
            "protect it. Countries that signed it are 'Parties'; they meet every two years at a 'Conference of Parties' (COP).",
            "Don't mix up: the **climate** COPs (UNFCCC - e.g. COP30 in Belem, Brazil, 2025) are different from **biodiversity** COPs (CBD).",
            "The big plan they follow is the **Kunming-Montreal Global Biodiversity Framework** (COP15, 2022) with **23 targets**, "
            "including '**30x30**' - protect 30% of land and sea by 2030. COP17's logo had 23 colours for these 23 targets.",
        ],
        "org": [("CBD", "Opened for signature at Rio Earth Summit 1992; in force 1993; Secretariat in Montreal, Canada")],
        "facts": [
            "COP17 venue: [[Yerevan, Armenia]]; president Hambardzum Matevosyan",
            "Theme: [[‘Taking Action for Nature’]]",
            "COP18: [[Quito, Ecuador, 2028]]",
            "India represented by Bhupender Yadav (MoEFCC)",
        ],
        "exam": "Venue-based questions + CBD vs UNFCCC confusion traps.",
    },
    {
        "title": "UNESCO adds Rajatarangini, Mahabharata and Arthashastra to its Asia-Pacific memory register",
        "tag": "MUST",
        "what": "UNESCO added three Indian works - **Kalhana's Rajatarangini**, the **Mahabharata** and **Kautilya's Arthashastra** - "
                "to the **Memory of the World Asia-Pacific (MOWCAP) Regional Register** at the 11th MOWCAP session in **Jakarta**. "
                "India now has **six** entries in this regional register.",
        "understand": [
            "UNESCO's **Memory of the World** programme (started **1992**) protects important documents and manuscripts, just as "
            "the World Heritage list protects monuments.",
            "**Rajatarangini** - 12th-century history of Kashmir by Kalhana. **Arthashastra** - ancient book on economics, statecraft "
            "and administration by Kautilya (Chanakya) - the 'first economics textbook' of India, so it is close to your syllabus!",
        ],
        "org": [("UNESCO", "Set up 1945; HQ Paris, France")],
        "facts": [
            "Works added: [[Rajatarangini, Mahabharata, Arthashastra]]",
            "Session: [[11th MOWCAP]], Jakarta, Indonesia",
            "India's total in regional register: [[6]]; dossiers by IGNCA",
        ],
        "exam": "Author-book matching (Kalhana - Rajatarangini; Kautilya - Arthashastra).",
    },
    {
        "title": "Exercise MALABAR 2026 begins in Japan; first-ever BIMSTEC maritime security exercise in Andamans",
        "tag": "GOOD",
        "what": "The **Quad** naval exercise **MALABAR 2026** (5-12 Nov) began south of Japan's Kanto region, hosted by **Japan**, "
                "with India (**INS Sahyadri**), USA, Japan and Australia. Separately, India hosted the **first-ever BIMSTEC "
                "Maritime Security Exercise** at **Sri Vijaya Puram** (Andaman & Nicobar), 30 Oct - 3 Nov.",
        "understand": [
            "**Quad** = India, USA, Japan, Australia - working for a 'free and open Indo-Pacific'. **Malabar** began in **1992** as an "
            "India-US exercise; Japan joined permanently in 2015 and Australia in 2020.",
            "**BIMSTEC** = Bay of Bengal Initiative for Multi-Sectoral Technical and Economic Cooperation - 7 countries around the "
            "Bay of Bengal. Sri Vijaya Puram is the new name of **Port Blair** (renamed 2024).",
        ],
        "org": [("BIMSTEC", "Set up 6 June 1997 (Bangkok Declaration); Secretariat Dhaka, Bangladesh; members: Bangladesh, Bhutan, India, Myanmar, Nepal, Sri Lanka, Thailand")],
        "facts": [
            "Malabar 2026 host: [[Japan]]; Indian ship [[INS Sahyadri]]",
            "BIMSTEC exercise: [[first-ever]], at [[Sri Vijaya Puram]]",
            "Theme: 'Shared Seas, Shared Security and Shared Prosperity'",
        ],
        "exam": "BIMSTEC members & Secretariat (Dhaka).",
    },
    {
        "title": "QS Asia University Rankings 2027: University of Hong Kong tops; IIT Delhi best in India at 66th",
        "tag": "GOOD",
        "what": "In **QS World University Rankings: Asia 2027**, the **University of Hong Kong** ranked 1st, followed by Peking "
                "and Tsinghua. **IIT Delhi (66th)** was India's highest. India had **325** universities - 2nd most after "
                "mainland China (448).",
        "understand": [
            "QS (Quacquarelli Symonds) is a **London-based** company that ranks universities every year. Ranking questions usually "
            "ask 'who topped' and 'India's best'.",
        ],
        "facts": [
            "Top: [[University of Hong Kong]]",
            "India's best: [[IIT Delhi - 66th]]",
            "India: [[325]] universities ranked (2nd most)",
        ],
        "exam": "Top rank + India's best rank.",
    },
    {
        "title": "Quick bites: international",
        "tag": "GOOD",
        "bites": [
            "**Iliana Iotova** became **Bulgaria's first elected female President** (57.58% votes). *Bulgaria: capital Sofia; "
            "adopted the euro on 1 January 2026.*",
            "**India-Kazakhstan Extradition Treaty** signed (extradition = handing over a wanted criminal to the other country). "
            "*Kazakhstan: capital Astana, currency tenge.*",
            "**20th ADMM and 13th ADMM-Plus** held in **Cebu, Philippines**; India and Malaysia co-chair the Experts' Working "
            "Group on Counter-Terrorism (2024-27). *ASEAN: founded 1967, Secretariat Jakarta.*",
        ],
        "exam": "Country - capital - currency triples.",
    },
    ],
})

# ============================== D. DEFENCE & SPACE ==============================
SECTIONS.append({
    "key": "D",
    "name": "Science, Space & Defence",
    "subtitle": "Only the big ones that exams ask.",
    "quote": ("Excellence is a continuous process and not an accident.", "A. P. J. Abdul Kalam"),
    "items": [
    {
        "title": "ISRO launches navigation satellite NVS-03 on GSLV-F18",
        "tag": "MUST",
        "what": "On **30 October 2026**, ISRO launched **NVS-03** on **GSLV-F18** from **Sriharikota**. It brings India's own GPS "
                "- **NavIC** - back to its minimum working strength of **four satellites**. It was the **20th GSLV flight**.",
        "understand": [
            "Your phone's map uses satellites to find your location. The USA has GPS; India built its own system, **NavIC** "
            "(Navigation with Indian Constellation, earlier called IRNSS), covering India and about 1,500 km around it. We don't want "
            "to depend on another country's GPS in a war or crisis.",
            "Some older NavIC satellites failed over the years, so ISRO is replacing them with the new **NVS series** "
            "(NVS-01 in 2023, NVS-02 in 2025, now NVS-03).",
            "ISRO also plans **four launch pads by 2029**, including an SSLV launch complex at **Kulasekarapattinam, Tamil Nadu**.",
        ],
        "org": [("ISRO", "Set up 15 August 1969; HQ Bengaluru; Chairman: V. Narayanan")],
        "facts": [
            "Satellite [[NVS-03]] on [[GSLV-F18]], ~2,250 kg, GTO orbit",
            "Restores NavIC to [[4 satellites]] (minimum operational)",
            "Launch site: Satish Dhawan Space Centre, Sriharikota (AP)",
        ],
        "exam": "NavIC = India's GPS; earlier name IRNSS.",
    },
    {
        "title": "Quick bites: defence",
        "tag": "GOOD",
        "bites": [
            "**DRDO test-fired Pralay** quasi-ballistic missile from Chandipur, Odisha - range up to **500 km**, speed about Mach 5.",
            "**Rs 53,866.50 crore** contracts for **8 Next Generation Corvettes** for the Navy: **GRSE** (Kolkata) builds 5, "
            "**Goa Shipyard** builds 3.",
            "**Air Chief Marshal Ashutosh Dixit** is the **29th Chief of the Air Staff**; he launched the 'VAYU' vision. "
            "**Air Marshal Inderpal Singh Walia** is the new Vice Chief (from 1 Nov 2026).",
            "**Exercise Tiger Triumph 2026** (5th edition) - India-USA tri-service disaster-relief exercise, Visakhapatnam.",
        ],
        "exam": "Pralay range and the IAF chief number.",
    },
    ],
})

# ============================== E. SPORTS & APPOINTMENTS ==============================
SECTIONS.append({
    "key": "E",
    "name": "Sports & Appointments",
    "subtitle": "Only firsts, records and Indian wins.",
    "quote": ("Discipline is the bridge between goals and accomplishment.", "Jim Rohn"),
    "items": [
    {
        "title": "Manisha Bhanwala: first Indian woman to win gold at the Senior World Wrestling Championships",
        "tag": "MUST",
        "what": "At the **Senior World Wrestling Championships 2026** in **Astana, Kazakhstan**, **Manisha Bhanwala** won gold in "
                "women's freestyle **59 kg** - the **first Indian woman** and only the **second Indian ever** (after **Sushil "
                "Kumar, 2010**) to become world champion. India won **4 medals** (1 gold, 2 silver, 1 bronze), all by women.",
        "understand": [
            "'First' and 'only' records are an examiner's favourite. The championships are run by **United World Wrestling "
            "(UWW)**, HQ Corsier-sur-Vevey, Switzerland. USA topped the medal table.",
        ],
        "facts": [
            "[[Manisha Bhanwala]] - gold, 59 kg - [[first Indian woman world champion]]",
            "Silver: Neelam Sirohi (50 kg), Kajal Dhochak (76 kg); Bronze: Tanu Sharma (72 kg)",
            "Venue: [[Astana, Kazakhstan]]",
        ],
        "exam": "Who was the first Indian (Sushil Kumar) vs first Indian woman (Manisha Bhanwala).",
    },
    {
        "title": "India wins Men's Asian Champions Trophy hockey for a record 6th time",
        "tag": "MUST",
        "what": "India beat **Japan 4-1** in the final of the 9th **Men's Asian Champions Trophy 2026** (held in **Jalandhar & "
                "Mohali, Punjab**) - a record **6th title** and a **hat-trick** (2023, 2024, 2026). Malaysia won bronze.",
        "understand": [
            "A 'hat-trick' means three in a row. India's six titles: 2011, 2016, 2018, 2023, 2024, 2026.",
        ],
        "facts": [
            "Final: [[India 4-1 Japan]]",
            "India's [[6th]] title, [[hat-trick]]",
            "Hosts: Jalandhar & Mohali, Punjab",
        ],
        "exam": "Title count and final opponent.",
    },
    {
        "title": "Quick bites: sports & appointments",
        "tag": "GOOD",
        "bites": [
            "**Andrea Kimi Antonelli** (Italy, Mercedes) became the **youngest-ever F1 World Champion** at 20 years 68 days, "
            "breaking **Sebastian Vettel's** 2010 record.",
            "**Lakshya Sen and P. V. Sindhu** won singles titles at the **Hylo Open 2026** (BWF Super 500), Saarbrucken, Germany. "
            "*BWF HQ: Kuala Lumpur.*",
            "India won both men's and women's titles at the **inaugural Commonwealth Kabaddi Championship** (Ahmedabad).",
            "**Rahul Dravid and Saina Nehwal** named athlete representatives on the **2030 Commonwealth Games** Organising Committee "
            "- the 2030 CWG will be held in **Ahmedabad**.",
            "**Jatin Kumar Nayak** - new CMD of **IREDA** (Indian Renewable Energy Development Agency; set up 1987; Navratna; under MNRE).",
            "**Balaji Nuthalapadi** - interim CEO of **Equitas Small Finance Bank** (HQ Chennai) after P. N. Vasudevan resigned; "
            "subject to RBI approval. *Small Finance Banks: licensed by RBI since 2015 to serve small borrowers; must give 75% of loans to priority sectors.*",
        ],
        "exam": "Bank and CPSE heads are the appointments most asked in banking exams.",
    },
    ],
})

# ---------------------------------------------------------------------------
IMPORTANT_DAYS = [
    ("31 Oct", "National Unity Day (Rashtriya Ekta Diwas)", "Birth anniversary of Sardar Vallabhbhai Patel (151st in 2026); first observed 2014"),
    ("2 Nov", "Intl Day to End Impunity for Crimes against Journalists (UN)", "Theme: 'Threats Evolve. Impunity Endures.'"),
    ("3 Nov", "Intl Day for Biosphere Reserves (UNESCO)", "5th edition; first in 2022; India has 18 biosphere reserves (13 in UNESCO network)"),
    ("5 Nov", "World Tsunami Awareness Day (UN/UNDRR)", "Theme: 'Be Tsunami Ready: Resilience Starts With You'; 11th edition; first 2016"),
    ("7 Nov", "National Cancer Awareness Day", "13th edition; first 2014; marks Marie Curie's birth anniversary"),
    ("7 Nov", "C. V. Raman's birth anniversary (138th)", "Nobel Physics 1930; National Science Day 28 Feb marks the Raman Effect"),
]

NUMBERS = [
    ("6 months", "Tenure of Suresh N. Patel banking committee"),
    ("Rs 10 lakh", "EDF exemption limit for service exports (RBI)"),
    ("4th", "NTSL is NPCI's 4th wholly-owned subsidiary"),
    ("8 years", "New KYC review period for eligible FPIs (from 3)"),
    ("12 -> 8 weeks", "OFS cooling-off for illiquid private InvITs"),
    ("15 Dec 2026", "IRDAI four-layer motor insurance starts"),
    ("1 Dec 2026", "PFRDA NPS naming rules + SEBI FPI KYC rules start"),
    ("USD 139.55 mn", "ADB loan to Puducherry (ADB's first there)"),
    ("90%", "GST provisional refund under inverted duty"),
    ("27.1% -> 2.6%", "India's extreme poverty, 2011 -> 2023 (World Bank)"),
    ("USD 3.00/day", "World Bank extreme poverty line (2021 PPP)"),
    ("Rs 4,371.10 cr", "VISTAR scheme outlay (MoSPI)"),
    ("Rs 14,500 cr / 92 GWh", "VGF for energy storage"),
    ("Rs 2,814 cr", "Capex support for lithium & nickel processing"),
    ("54% / 9.59%", "Top-5 states' share / growth of manufacturing GVA (ASI)"),
    ("24th / Rs 18,690 cr", "PM-KISAN instalment / amount"),
    ("74th", "EPFO Foundation Day (1 Nov)"),
    ("7 / 15 days", "VB-G RAM G grievance investigation / resolution"),
    ("Rs 3,788.04 cr", "Fast Track Special Courts till March 2031"),
    ("116th", "Bahamas in International Solar Alliance"),
    ("66th", "IIT Delhi in QS Asia 2027"),
    ("4 satellites", "NavIC minimum strength restored by NVS-03"),
    ("6th", "India's Men's Asian Champions Trophy hockey titles"),
]

DROPPED_INTRO = ("These items were removed from the main cards because they are rarely asked in banking exams. "
                 "But so that you miss nothing, here is every one of them in a single line. Read once; "
                 "the yellow part is the only thing worth remembering.")

DROPPED = [
    ("National events & MoUs", [
        "**ESTIC 2026** (2nd edition, 27-29 Oct) - opened by [[PM Modi at Bharat Mandapam]]; organised by CSIR with CSIR-NIIST.",
        "**VISV-2026** (Vision, Innovation, Synergy, Values) - DRDO defence event with CENJOWS, opened by MoS Defence [[Sanjay Seth]] at Manekshaw Centre.",
        "**Postage stamps** on breast cancer awareness - [[Rs 25 and Rs 50]] stamps released by Department of Posts.",
        "**IN-SPACe** picked [[6 private space firms]] for grants up to Rs 1 crore each under the AI INSPIRED programme.",
        "**PM's Gujarat visit** - [[Rashtriya Ekta Diwas]] at Ekta Nagar; 31 projects worth Rs 426.71 crore there (Ekta Cruise, IRCTC hotel).",
        "**BRICS Sustainable Lifestyle Week** (1-7 Nov) - launched in [[Imphal, Manipur]], inspired by Mission LiFE.",
        "**Assam - IBA (Belgium)** Rs 600 crore MoU for a Proton Beam Therapy Centre at GMCH Guwahati - [[India's first in the public sector]].",
        "**MoPR - CESL MoU** - EV charging and battery-swapping stations on [[Panchayat land]].",
        "**183rd seismological observatory** opened at [[Kishtwar, J&K]] (J&K now has 4).",
        "**Siri cattle** Centre of Excellence announced for [[Sikkim]]; NDMU launched under White Revolution 2.0.",
        "**Skill India International Centre** in Assam + 2 ITI clusters (Jorhat, Tinsukia) under [[PM-SETU]].",
        "**Pune Metro** projects worth ~[[Rs 21,800 crore]]; the Pink Line is run entirely by women.",
        "**Bihar** - [[first state]] with a comprehensive Silt Management Policy (2026).",
        "**1st International Maize Conference** - [[Hyderabad]]; India's maize output ~55 MT, target 75 MT.",
        "**TRAI 'Network Anubhav'** - dashboard to check mobile network quality using MySpeed and MyCall app data.",
        "**IICA - IAMC (Hyderabad) MoU** - to strengthen [[Alternative Dispute Resolution]] (mediation, arbitration).",
        "**Vayo Samman Rashtriya Abhiyan** - campaign for senior citizens under [[AVYAY]]; 5C model.",
        "**NITI Aayog - GIZ (Germany)** agreement under NDC-TIA II to cut emissions from [[road freight]].",
        "**CSIR - DAKSHIN** Letter of Association for [[Global South]] science cooperation (DAKSHIN hosted by RIS).",
        "**Ministry of Culture - Google Arts & Culture** MoU to [[digitise India's heritage]].",
        "**MoMSME - Samsung** 3-year MoU for electronics training at 15 MSME Technology Centres.",
        "**MANAGE Hyderabad** recognised as a [[Centre of Excellence-Skills]] in agriculture by MSDE.",
        "**IZI Enterprise** got a DRDO order for its [[IZI VANA]] surveillance drone.",
    ]),
    ("Awards & appointments", [
        "**ABU Broadcast Engineering Excellence Award 2026** - [[Nongmaithem Nandakumar Singh]] (Prasar Bharati).",
        "**President's Colour** given to [[Chandigarh Police]] on its 60th Raising Day by Amit Shah.",
        "**Coal mine Star Ratings FY25** (Raipur) - 50 five-star mines; opencast 1st: NCL & NTPC; underground 1st: [[SCCL]].",
        "**Dinesh Vitthalrao Ganvir** - [[55th DG of Geological Survey of India]].",
        "**Air Marshal Mehtab Singh Deswal** - new chief (AOC-in-C) of IAF's [[Eastern Air Command]].",
    ]),
    ("Science, defence & environment", [
        "**Pakistan** tested its first home-made air-to-air missile [[Fa'az]] from a JF-17 jet.",
        "**GRSE delivered 'Amini'** - 5th of 8 anti-submarine shallow water craft; named after [[Amini Island, Lakshadweep]].",
        "**Mini-moon 2026 QQ8** - a 1-metre asteroid held by Earth's gravity until [[December 2026]].",
        "**New catfish** [[Exostoma nasibarbatum]] found in Chandel, Manipur.",
        "**New plant** [[Disporum kamakhasiense]] found in Assam and Meghalaya.",
    ]),
    ("Sports", [
        "**Mexico City Grand Prix 2026** - won by [[Max Verstappen]] (Red Bull).",
        "**Glenn Maxwell** (Australia) retired from [[international cricket]] after 14 years.",
        "**Tammer Boxing Tournament** (Finland) - India topped with [[14 medals]] (4 gold).",
    ]),
    ("Obituaries", [
        "**Ravindra Kishore Sinha** (75) - former BJP [[Rajya Sabha]] MP.",
        "**Alan Jones** (80) - Australian [[1980 F1 World Champion]] (Williams).",
        "**Ved Rahi** (93) - [[Dogri]] writer and filmmaker; Sahitya Akademi Award 1983.",
        "**Nand Lal** (72) - ex-SPG commando, 4-time MLA from [[Rampur, Himachal Pradesh]].",
        "**Dr Ashok Kumar Mahapatra** (74) - neurosurgeon, [[Padma Shri 2025]].",
    ]),
    ("Days", [
        "**World Vegan Day** - [[1 November]] (first observed 1994).",
        "**Intl Day against Violence & Bullying at School** - [[first Thursday of November]] (5 Nov in 2026).",
        "**Intl Day for Preventing Exploitation of the Environment in War** - [[6 November]] (since 2002).",
    ]),
    ("State news", [
        "**Tamil Nadu** - agreement with Digital Bharat Nidhi to expand [[BharatNet]] rural broadband.",
        "**Odisha** - 3-year MoU with [[J-PAL South Asia]] for evidence-based policymaking.",
        "**Chhattisgarh** - [[Orange Oakleaf]] butterfly proposed as the first State Butterfly.",
    ]),
]

FIRSTS_INTRO = ("Examiners love 'first' questions. Here is every first, first-ever, inaugural and record from this week's news "
                "(including the removed items), plus the firsts from the background boxes. Learn the yellow part.")

FIRSTS = [
    ("First-time news this week", [
        ("Sports", "[[Manisha Bhanwala]] - first Indian woman to win gold at the Senior World Wrestling Championships (59 kg, Astana). Only the 2nd Indian ever after Sushil Kumar (2010)."),
        ("Sports", "[[Inaugural Commonwealth Kabaddi Championship]] (Ahmedabad) - India won both the men's and women's titles."),
        ("Sports", "[[Andrea Kimi Antonelli]] - youngest-ever F1 World Champion (20 years 68 days), breaking Sebastian Vettel's record."),
        ("Sports", "[[India]] - record 6th Men's Asian Champions Trophy hockey title and a hat-trick (2023, 2024, 2026)."),
        ("Banking", "[[ADB]] - USD 139.55 million loan is ADB's first engagement in the UT of Puducherry."),
        ("Defence", "[[First-ever BIMSTEC Maritime Security Exercise]] - hosted by India at Sri Vijaya Puram, Andaman & Nicobar."),
        ("Defence", "[[Exercise Tiger Triumph 2026]] (India-USA) - NDRF took part for the first time."),
        ("Defence", "[[Fa'az]] - Pakistan's first indigenously developed air-to-air missile."),
        ("World", "[[Iliana Iotova]] - Bulgaria's first democratically elected female President."),
        ("Energy", "[[Bharat Renewable Energy Summit (BRES) 2026]] - 1st edition, New Delhi; theme 'Invest. Innovate. Inspire'."),
        ("Agriculture", "[[1st International Maize Conference]] - Hyderabad, Telangana (2-4 Nov)."),
        ("States", "[[Bihar]] - first state with a comprehensive Silt Management Policy (2026)."),
        ("States", "[[Assam]] - Guwahati Proton Beam Therapy Centre will be India's first in the public sector (3rd overall)."),
        ("States", "[[Chhattisgarh]] - Orange Oakleaf proposed as its first State Butterfly."),
        ("Appointments", "[[Varsha Ashok Agalwe]] - 1st woman DG of the Geological Survey of India (retired; Dinesh V. Ganvir is the 55th DG)."),
        ("Obituary", "[[Alan Jones]] - first driver to win the F1 Drivers' title for Williams (1980); 2nd Australian champion."),
    ]),
    ("Firsts from the background boxes", [
        ("Organisation", "[[International Solar Alliance]] - first international organisation with its HQ in India (Gurugram)."),
        ("Banking", "[[Kotak Mahindra Bank]] - first NBFC in India to convert into a bank (2003)."),
        ("Finance", "[[GIFT City]] (Gandhinagar) - India's first International Financial Services Centre (IFSC)."),
        ("Labour", "[[Code on Social Security, 2020]] - first law to legally recognise gig and platform workers."),
        ("Railways", "[[Mumbai-Ahmedabad]] (508 km) - India's first bullet train corridor."),
        ("Science", "[[C. V. Raman]] - first Indian physicist to win the Nobel Prize (Physics, 1930)."),
        ("Sports", "[[Sushil Kumar]] - first Indian wrestler to become world champion (66 kg, 2010)."),
        ("Navy", "[[Malabar]] - started in 1992 as an India-US exercise."),
    ]),
]

FIRST_OBSERVED = [
    ("National Unity Day", "31 Oct", "2014"),
    ("World Vegan Day", "1 Nov", "1994"),
    ("Intl Day to End Impunity for Crimes against Journalists", "2 Nov", "2014"),
    ("Intl Day for Biosphere Reserves", "3 Nov", "2022"),
    ("World Tsunami Awareness Day", "5 Nov", "2016"),
    ("Intl Day against Violence & Bullying at School", "1st Thursday of Nov", "2020"),
    ("Intl Day for Preventing Exploitation of Environment in War", "6 Nov", "2002"),
    ("National Cancer Awareness Day", "7 Nov", "2014"),
]

CLOSING_QUOTE = ("Don't watch the clock; do what it does. Keep going.", "Sam Levenson")
