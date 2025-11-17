# Database Design

## Tables and Fields

### **City**
| Name (PK) | State (PK) | Population |
|-----------|------------|------------|
| VARCHAR(50) | CHAR(2) | INT |

---

### **Store**
| StoreNumber (PK) | PhoneNumber | StreetAddress | CityName (FK) | State (FK) | Zipcode |
|------------------|-------------|---------------|---------------|------------|---------|
| VARCHAR(20) | VARCHAR(20) | VARCHAR(100) | VARCHAR(50) | CHAR(2) | VARCHAR(10) |

- **Foreign Key:** (CityName, State) → City(Name, State)

---

### **Date**
| CalendarDate (PK) |
|-------------------|
| DATE |

---

### **MembershipType**
| Type (PK) |
|-----------|
| VARCHAR(20) |

---

### **Membership**
| MemberID (PK) | Type (FK) | SignupStoreNumber (FK) | SignupDate (FK) |
|---------------|-----------|-----------------------|-----------------|
| VARCHAR(20) | VARCHAR(20) | VARCHAR(20) | DATE |

- **Foreign Keys:**  
  - SignupStoreNumber → Store(StoreNumber)  
  - SignupDate → Date(CalendarDate)  
  - Type → MembershipType(Type)

---

### **Holiday**
| CalendarDate (PK, FK) | Name |
|-----------------------|------|
| DATE | VARCHAR(50) |

- **Foreign Key:** CalendarDate → Date(CalendarDate)

---

### **Manufacturer**
| ID (PK) | Name | MaxDiscount |
|---------|------|-------------|
| VARCHAR(20) | VARCHAR(100) | DECIMAL(5,2) |

---

### **Product**
| PID (PK) | Name | RetailPrice | ManufacturerID (FK) |
|----------|------|-------------|---------------------|
| VARCHAR(20) | VARCHAR(100) | DECIMAL(10,2) | VARCHAR(20) |

- **Foreign Key:** ManufacturerID → Manufacturer(ID)

---

### **Category**
| Name (PK) |
|-----------|
| VARCHAR(50) |

---

### **ProductCategory**
| PID (PK, FK) | CategoryName (PK, FK) |
|--------------|----------------------|
| VARCHAR(20) | VARCHAR(50) |

- **Foreign Keys:**  
  - PID → Product(PID)  
  - CategoryName → Category(Name)

---

### **Promotion**
| CalendarDate (PK, FK) | ProductPID (PK, FK) | SalePrice |
|-----------------------|---------------------|-----------|
| DATE | VARCHAR(20) | DECIMAL(10,2) |

- **Foreign Keys:**  
  - CalendarDate → Date(CalendarDate)  
  - ProductPID → Product(PID)

---

### **DailySales**
| StoreNumber (PK, FK) | ProductPID (PK, FK) | CalendarDate (PK, FK) | Quantity |
|----------------------|---------------------|-----------------------|----------|
| VARCHAR(20) | VARCHAR(20) | DATE | INT |

- **Foreign Keys:**  
  - StoreNumber → Store(StoreNumber)  
  - ProductPID → Product(PID)  
  - CalendarDate → Date(CalendarDate)

---

## Notes

- **PK** = Primary Key  
- **FK** = Foreign Key  
- Composite keys are indicated by multiple columns marked as (PK).
- All foreign key relationships are explicitly listed for clarity.
