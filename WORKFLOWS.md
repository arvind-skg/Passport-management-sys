# System Workflows

## 1. Application Submission Workflow

```
START
  ↓
Applicant Registration
  ├─ Fill personal info
  ├─ Add addresses
  └─ Get Applicant ID
  ↓
Submit Application
  ├─ Select PSO
  ├─ Choose passport type (Fresh/Renewal/Tatkal)
  ├─ Calculate priority score
  ├─ Auto-assign officer (by workload)
  ├─ Set completion deadline
  └─ Create document verification entries
  ↓
System Notification
  ├─ Applicant ID: ####
  ├─ Application ID: ####
  ├─ Assigned Officer: Name
  └─ Estimated Completion: Date
  ↓
END
```

---

## 2. Document Verification Workflow

```
Document Verification Process
  ├─ Birth Certificate
  │  ├─ Pending → Officer Reviews
  │  ├─ Approved ✓ (with remarks)
  │  └─ Rejected ✗ (with remarks)
  │
  ├─ ID Proof (Aadhar/PAN)
  │  ├─ Pending → Officer Reviews
  │  ├─ Approved ✓
  │  └─ Rejected ✗
  │
  ├─ Address Proof
  │  ├─ Pending → Officer Reviews
  │  ├─ Approved ✓
  │  └─ Rejected ✗
  │
  └─ Photograph
     ├─ Pending → Officer Reviews
     ├─ Approved ✓
     └─ Rejected ✗
  
  All Approved?
    ├─ YES → Update Application Status: "Verified"
    └─ NO → Keep Status: "Under Verification"
```

---

## 3. Passport Generation Workflow

```
Ready for Issuance?
  ├─ NO → Application not ready
  ├─ YES → All documents verified
  ├─ YES → Generate unique passport number
  ├─ YES → Set issue date (today)
  ├─ YES → Set expiry date (today + 10 years)
  ├─ YES → Record issuing officer
  └─ YES → Update status: "Active"
  
Create Passport Record
  ├─ Passport ID: Auto-generated
  ├─ Passport Number: L########
  ├─ Applicant: Linked
  ├─ Application: Linked
  ├─ Issue Date: YYYY-MM-DD HH:MM:SS
  ├─ Expiry Date: YYYY-MM-DD (10 years later)
  └─ Status: Active
  
Update Application
  └─ Status: "Passport Issued"
  
PASSPORT READY FOR COLLECTION
```

---

## 4. Officer Assignment Logic

```
Submit Application
  ↓
Get Available Officers in PSO
  │
  Filter:
  ├─ Current Workload < Max Capacity
  └─ Same PSO as application
  │
Order by:
  └─ Current Workload (ascending)
  │
Select:
  └─ Officer with LEAST workload
  │
Assign Officer:
  ├─ Link to application
  └─ Increment workload counter
```

---

## 5. Priority System

```
Passport Type Selection
  │
  ├─ TATKAL (High Priority)
  │  ├─ Priority Score: 10
  │  ├─ Completion Time: 1 day
  │  ├─ Processing Order: First
  │  └─ Use Case: Urgent travel
  │
  ├─ RENEWAL (Medium Priority)
  │  ├─ Priority Score: 5
  │  ├─ Completion Time: 5 days
  │  ├─ Processing Order: Second
  │  └─ Use Case: Expired passport
  │
  └─ FRESH (Normal Priority)
     ├─ Priority Score: 1
     ├─ Completion Time: 10 days
     ├─ Processing Order: Third
     └─ Use Case: First-time passport
```

---

## 6. Database Relationships

```
PSO (Offices)
├── 1 ──→ M Officer (Staff)
│   ├── 1 ──→ M Application (Cases)
│   │   ├── 1 ──→ M DocumentVerification
│   │   └── 1 ──→ 1 Passport
│   ├── 1 ──→ M DocumentVerification (Verified by)
│   └── 1 ──→ M Passport (Issued by)
│
Applicant (Citizens)
├── 1 ──→ M Address (Permanent + Residential)
├── 1 ──→ M Application (Applications)
└── 1 ──→ M Passport (Current + Renewed)
```

---

## 7. System Architecture

```
┌─────────────────────────────────────────────┐
│         WEB BROWSER (Client Layer)          │
├─────────────────────────────────────────────┤
│  Home │ Dashboard │ Register │ Application │
│       │           │          │             │
└──────────────────┬──────────────────────────┘
                   │ HTTP/REST
┌──────────────────▼──────────────────────────┐
│      FLASK APPLICATION SERVER (App Layer)   │
├──────────────────────────────────────────────┤
│  Routes:                                     │
│  ├─ /api/applicant (Register, Search)      │
│  ├─ /api/application (Submit, Track)       │
│  ├─ /api/verification (Verify Docs)        │
│  ├─ /api/passport (Issue, Renew)           │
│  ├─ /api/officer (Assign, Workload)        │
│  └─ /api/pso (Dashboard, Stats)            │
│                                              │
│  Templates:                                  │
│  ├─ index.html (Home)                      │
│  ├─ register.html (Registration)           │
│  ├─ application.html (Submit)              │
│  ├─ dashboard.html (Analytics)             │
│  └─ search.html (Tracking)                 │
│                                              │
└──────────────────┬──────────────────────────┘
                   │ SQL
┌──────────────────▼──────────────────────────┐
│    POSTGRESQL DATABASE (Data Layer)          │
├──────────────────────────────────────────────┤
│ Tables:                                      │
│ ├─ PSO (Locations)                         │
│ ├─ Officer (Staff)                         │
│ ├─ Applicant (Citizens)                    │
│ ├─ Address (Applicant Addresses)           │
│ ├─ Application (Cases)                     │
│ ├─ DocumentVerification (Tracking)         │
│ └─ Passport (Issued Passports)             │
│                                              │
└──────────────────────────────────────────────┘
```

---

## 8. Data Flow Diagram

```
┌──────────────┐
│  Applicant   │
└──────┬───────┘
       │ Registers
       ▼
┌──────────────────────┐      ┌─────────┐
│ Create Applicant     │─────→│ Address │
│ - Personal Info      │      │ Storage │
│ - Address            │      └─────────┘
└──────┬───────────────┘
       │
       │ Submits
       ▼
┌─────────────────────────────┐
│ Create Application          │
│ - Select Passport Type      │
│ - Choose PSO                │
└──────┬──────────────────────┘
       │
       ├─ Assign Officer
       │  (Auto-load balance)
       │
       ├─ Set Priority Score
       │  (Tatkal/Renewal/Fresh)
       │
       ├─ Calculate Deadline
       │  (Based on type)
       │
       └─ Create Verification
          (Document entries)
           │
           ▼
    ┌─────────────────┐
    │ Pending Review  │
    └────────┬────────┘
             │
             ├─ Birth Certificate [Verify]
             ├─ ID Proof [Verify]
             ├─ Address Proof [Verify]
             └─ Photograph [Verify]
              │
              ▼
    ┌──────────────────┐
    │ All Verified? ✓  │
    └────────┬─────────┘
             │
             ├─ Generate Passport Number
             ├─ Set Issue Date
             ├─ Set Expiry Date (10 years)
             ├─ Record Officer
             └─ Create Passport Record
              │
              ▼
    ┌──────────────────────┐
    │ PASSPORT ISSUED ✓    │
    │ Ready for Collection │
    └──────────────────────┘
```

---

## 9. Officer Workload Algorithm

```
When Application Submitted:
  │
  ├─ Query Officers in PSO
  │  WHERE current_workload < max_capacity
  │
  ├─ Sort by current_workload (ASC)
  │
  ├─ Select first officer
  │  (Officer with least work)
  │
  ├─ Increment officer.current_workload += 1
  │
  └─ Assign to application
     application.officer_id = selected_officer_id


EXAMPLE:
  Officer A: 30/50 workload (60% utilized)
  Officer B: 15/50 workload (30% utilized)  ← SELECTED
  Officer C: 42/50 workload (84% utilized)
```

---

## 10. Application Status Progression

```
┌─────────────┐
│  Submitted  │ ← Initial state
└──────┬──────┘
       │ Documents submitted
       ▼
┌──────────────────────┐
│ Under Verification   │ ← Documents being reviewed
└──────┬───────────────┘
       │ All documents approved
       ▼
┌──────────────────────┐
│     Verified         │ ← Ready for processing
└──────┬───────────────┘
       │ Process documents
       ▼
┌──────────────────────┐
│    Processing        │ ← In progress
└──────┬───────────────┘
       │ All processing done
       ▼
┌──────────────────────┐
│Ready for Issuance    │ ← Ready for passport
└──────┬───────────────┘
       │ Issue passport
       ▼
┌──────────────────────┐
│ Passport Issued ✓    │ ← FINAL STATE
└──────────────────────┘

Alternative Path (Rejection):
       ↓
┌──────────────────────┐
│     Rejected         │ ← Application rejected
└──────────────────────┘
```

---

## 11. Search & Tracking

```
User Input
  │
  ├─ Search by Application ID
  │  → Get Application Details
  │  → Show Documents Status
  │  → Show Officer Assigned
  │  → Show Estimated Date
  │
  ├─ Search by Applicant Email
  │  → Get Applicant Info
  │  → Show All Applications
  │  → Show Application History
  │
  ├─ Search by Aadhar Number
  │  → Get Applicant Details
  │  → Show Address Info
  │  → Show All Applications
  │
  └─ Search by Passport Number
     → Get Passport Details
     → Show Applicant Info
     → Show Issue/Expiry Dates
     → Show Status
```

---

## 12. Analytics Dashboard

```
Dashboard Components:

┌─────────────────────┐
│ Total Statistics    │
├─────────────────────┤
│ • Total Applications│
│ • By Status         │
│ • By Type           │
└─────────────────────┘

┌─────────────────────┐
│ Status Distribution │
├─────────────────────┤
│ [Pie Chart]         │
│ Submitted    : 30%  │
│ Verified     : 40%  │
│ Processing   : 20%  │
│ Issued       : 10%  │
└─────────────────────┘

┌─────────────────────┐
│ Officer Workload    │
├─────────────────────┤
│ Officer A: 30/50 60%│
│ Officer B: 15/50 30%│
│ Officer C: 42/50 84%│
│ Officer D: 25/50 50%│
└─────────────────────┘

┌─────────────────────┐
│ PSO Performance     │
├─────────────────────┤
│ Delhi    : 45 apps  │
│ Mumbai   : 32 apps  │
│ Bangalore: 28 apps  │
│ Chennai  : 22 apps  │
└─────────────────────┘
```

---

**Last Updated**: April 16, 2026  
**Documentation Status**: Complete
