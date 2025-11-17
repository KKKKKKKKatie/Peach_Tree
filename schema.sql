-- create the database first
DROP DATABASE IF EXISTS peachtree;
CREATE DATABASE peachtree;
USE peachtree;

CREATE TABLE City (
    Name VARCHAR(50) NOT NULL,
    State VARCHAR(50) NOT NULL,
    Population INT NOT NULL,
    PRIMARY KEY (Name, State)
);

CREATE TABLE Store (
    StoreNumber VARCHAR(20) NOT NULL,
    PhoneNumber VARCHAR(20) NOT NULL,
    StreetAddress VARCHAR(100) NOT NULL,
    CityName VARCHAR(50) NOT NULL,
    State VARCHAR(50) NOT NULL,
    Zipcode VARCHAR(10) NOT NULL,
    PRIMARY KEY (StoreNumber),
    FOREIGN KEY (CityName, State) REFERENCES City(Name, State)
);

CREATE TABLE Date (
    CalendarDate DATE NOT NULL,
    PRIMARY KEY (CalendarDate)
);

CREATE TABLE MembershipType (
    Type VARCHAR(20) NOT NULL,
    PRIMARY KEY (Type)
);

CREATE TABLE Membership (
    MemberID VARCHAR(20) NOT NULL,
    Type VARCHAR(20) NOT NULL,
    SignupStoreNumber VARCHAR(20) NOT NULL,
    SignupDate DATE NOT NULL,
    PRIMARY KEY (MemberID),
    FOREIGN KEY (SignupStoreNumber) REFERENCES Store(StoreNumber),
    FOREIGN KEY (SignupDate) REFERENCES Date (CalendarDate),
    FOREIGN KEY (Type) REFERENCES MembershipType(Type)
);

CREATE TABLE Holiday (
    CalendarDate DATE NOT NULL,
    Name VARCHAR(50) NOT NULL,
    PRIMARY KEY (CalendarDate),
    FOREIGN KEY (CalendarDate) REFERENCES Date(CalendarDate)
);

CREATE TABLE Manufacturer (
    ID VARCHAR(20) NOT NULL,
    Name VARCHAR(100) NOT NULL,
    MaxDiscount DECIMAL(5,2),
    PRIMARY KEY (ID)
);

CREATE TABLE Product (
    PID VARCHAR(20) NOT NULL,
    Name VARCHAR(100) NOT NULL,
    RetailPrice DECIMAL(10,2) NOT NULL,
    ManufacturerID VARCHAR(20) NOT NULL,
    PRIMARY KEY (PID),
    FOREIGN KEY (ManufacturerID) REFERENCES Manufacturer(ID)
);

CREATE TABLE Category (
    Name VARCHAR(50) NOT NULL,
    PRIMARY KEY (Name)
);

CREATE TABLE ProductCategory (
    PID VARCHAR(20) NOT NULL,
    CategoryName VARCHAR(50) NOT NULL,
    PRIMARY KEY (PID, CategoryName),
    FOREIGN KEY (PID) REFERENCES Product(PID),
    FOREIGN KEY (CategoryName) REFERENCES Category(Name)
);

CREATE TABLE Promotion (
    CalendarDate DATE NOT NULL,
    ProductPID VARCHAR(20) NOT NULL,
    SalePrice DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (CalendarDate, ProductPID),
    FOREIGN KEY (CalendarDate) REFERENCES Date(CalendarDate),
    FOREIGN KEY (ProductPID) REFERENCES Product(PID)
);

CREATE TABLE DailySales (
    StoreNumber VARCHAR(20) NOT NULL,
    ProductPID VARCHAR(20) NOT NULL,
    CalendarDate DATE NOT NULL,
    Quantity INT NOT NULL,
    PRIMARY KEY (StoreNumber, ProductPID, CalendarDate),
    FOREIGN KEY (StoreNumber) REFERENCES Store(StoreNumber),
    FOREIGN KEY (ProductPID) REFERENCES Product(PID),
    FOREIGN KEY (CalendarDate) REFERENCES Date(CalendarDate)
);
