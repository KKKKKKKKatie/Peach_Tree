-- Report 1 – Manufacturer’s Product Report
SELECT 
    m.ID AS ManufacturerID,
    m.Name AS ManufacturerName,
    COUNT(p.PID) AS NumProductsByManu,
    AVG(p.RetailPrice) AS AvgRetailPrice,
    MIN(p.RetailPrice) AS MinRetailPrice,
    MAX(p.RetailPrice) AS MaxRetailPrice,
    (MAX(p.RetailPrice) - MIN(p.RetailPrice)) AS RetailPriceRange
FROM Manufacturer AS m
JOIN Product AS p 
    ON m.ID = p.ManufacturerID
GROUP BY m.ID, m.Name
ORDER BY AvgRetailPrice DESC
LIMIT 100;


-- Report 1 Drill-down: Manufacturer's Products with Categories
SELECT 
    p.PID,
    p.Name AS ProductName,
    GROUP_CONCAT(DISTINCT pc.CategoryName ORDER BY pc.CategoryName SEPARATOR '/') AS Categories,
    p.RetailPrice
FROM Product AS p
JOIN ProductCategory AS pc 
    ON p.PID = pc.PID
WHERE p.ManufacturerID = '$SelectedManufacturerID'
GROUP BY p.PID, p.Name, p.RetailPrice
ORDER BY p.RetailPrice DESC, p.PID ASC;

-- Report 2 – Category Report
SELECT 
    c.Name AS CategoryName,
    COUNT(DISTINCT pc.PID) AS ProductCount,
    COUNT(DISTINCT p.ManufacturerID) AS ManufacturerCount,
    AVG(p.RetailPrice) AS AvgRetailPrice,
    SUM(
        CASE 
            WHEN pr.SalePrice IS NOT NULL THEN ds.Quantity * pr.SalePrice
            ELSE ds.Quantity * p.RetailPrice
        END
    ) AS TotalRevenue
FROM Category c
JOIN ProductCategory pc ON c.Name = pc.CategoryName
JOIN Product p ON pc.PID = p.PID
LEFT JOIN DailySales ds ON p.PID = ds.ProductPID
LEFT JOIN Promotion pr ON ds.ProductPID = pr.ProductPID AND ds.CalendarDate = pr.CalendarDate
GROUP BY c.Name
ORDER BY c.Name ASC;

-- Report 3 – Actual vs Predicted Revenue for Speaker units
SELECT 
    p.PID,
    p.Name AS ProductName,
    p.RetailPrice,
    SUM(ds.Quantity) AS TotalUnitsSold,
    SUM(CASE WHEN pr.SalePrice IS NOT NULL THEN ds.Quantity ELSE 0 END) AS UnitsSoldAtDiscount,
    SUM(CASE WHEN pr.SalePrice IS NULL THEN ds.Quantity ELSE 0 END) AS UnitsSoldAtRetail,
    SUM(ds.Quantity * COALESCE(pr.SalePrice, p.RetailPrice)) AS ActualRevenue,
    SUM(
        CASE 
            WHEN pr.SalePrice IS NOT NULL THEN 0.75 * ds.Quantity * p.RetailPrice
            ELSE ds.Quantity * p.RetailPrice
        END
    ) AS PredictedRevenue,
    SUM(
        ds.Quantity * COALESCE(pr.SalePrice, p.RetailPrice)
        - 
        CASE 
            WHEN pr.SalePrice IS NOT NULL THEN 0.75 * ds.Quantity * p.RetailPrice
            ELSE ds.Quantity * p.RetailPrice
        END
    ) AS RevenueDifference
FROM Product p
JOIN ProductCategory pc ON p.PID = pc.PID
JOIN Category c ON pc.CategoryName = c.Name
LEFT JOIN DailySales ds ON p.PID = ds.ProductPID
LEFT JOIN Promotion pr ON ds.ProductPID = pr.ProductPID AND ds.CalendarDate = pr.CalendarDate
WHERE c.Name = 'Speaker'
GROUP BY p.PID, p.Name, p.RetailPrice
HAVING ABS(RevenueDifference) > 5000
ORDER BY RevenueDifference DESC;

-- Report 4 – Store Revenue by Year by State
SELECT 
    s.State,
    s.StoreNumber,
    s.StreetAddress,
    s.Zipcode,
    s.CityName,
    YEAR(ds.CalendarDate) AS SalesYear,
    SUM(
        CASE 
            WHEN pr.SalePrice IS NOT NULL THEN ds.Quantity * pr.SalePrice
            ELSE ds.Quantity * p.RetailPrice
        END
    ) AS TotalRevenue,
    SUM(CASE WHEN pr.SalePrice IS NULL THEN ds.Quantity * p.RetailPrice ELSE 0 END) AS RevenueAtRetail,
    SUM(CASE WHEN pr.SalePrice IS NOT NULL THEN ds.Quantity * pr.SalePrice ELSE 0 END) AS RevenueAtDiscount
FROM Store s
JOIN DailySales ds ON s.StoreNumber = ds.StoreNumber
JOIN Product p ON ds.ProductPID = p.PID
LEFT JOIN Promotion pr ON ds.ProductPID = pr.ProductPID AND ds.CalendarDate = pr.CalendarDate
WHERE s.State = ? -- Replace ? with selected state
GROUP BY s.State, s.StoreNumber, s.StreetAddress, s.Zipcode, s.CityName, SalesYear
ORDER BY SalesYear DESC, TotalRevenue DESC;

-- Report 5 – Air Conditioners on Groundhog Day
SELECT 
    YEAR(ds.CalendarDate) AS Year,
    SUM(ds.Quantity) AS TotalUnitsSold,
    SUM(ds.Quantity) / 365 AS AvgUnitsPerDay,
    SUM(CASE WHEN MONTH(ds.CalendarDate) = 2 AND DAY(ds.CalendarDate) = 2 THEN ds.Quantity ELSE 0 END) AS UnitsSoldOnGroundhogDay
FROM DailySales ds
JOIN Product p ON ds.ProductPID = p.PID
JOIN ProductCategory pc ON p.PID = pc.PID
JOIN Category c ON pc.CategoryName = c.Name
WHERE c.Name = 'Air Conditioning'
GROUP BY Year
ORDER BY Year ASC;

-- Report 6 – State with Highest Volume for each Category (for a given year and month)
SELECT CategoryName, State, TotalUnitsSold
FROM (
    SELECT 
        c.Name AS CategoryName,
        s.State,
        SUM(ds.Quantity) AS TotalUnitsSold,
        RANK() OVER (PARTITION BY c.Name ORDER BY SUM(ds.Quantity) DESC) AS rnk
    FROM Category c
    JOIN ProductCategory pc ON c.Name = pc.CategoryName
    JOIN Product p ON pc.PID = p.PID
    JOIN DailySales ds ON p.PID = ds.ProductPID
    JOIN Store s ON ds.StoreNumber = s.StoreNumber
    WHERE YEAR(ds.CalendarDate) = ? AND MONTH(ds.CalendarDate) = ?
    GROUP BY c.Name, s.State
) ranked
WHERE rnk = 1
ORDER BY CategoryName ASC;

-- Report 7 – Revenue by Population
SELECT 
    YEAR(store_revenue.CalendarDate) AS Year,
    AVG(CASE WHEN ci.Population < 3700000 THEN revenue ELSE NULL END) AS AvgRevenueSmall,
    AVG(CASE WHEN ci.Population >= 3700000 AND ci.Population < 6700000 THEN revenue ELSE NULL END) AS AvgRevenueMedium,
    AVG(CASE WHEN ci.Population >= 6700000 AND ci.Population < 9000000 THEN revenue ELSE NULL END) AS AvgRevenueLarge,
    AVG(CASE WHEN ci.Population >= 9000000 THEN revenue ELSE NULL END) AS AvgRevenueExtraLarge
FROM (
    SELECT 
        ds.StoreNumber,
        ds.CalendarDate,
        SUM(
            CASE 
                WHEN pr.SalePrice IS NOT NULL THEN ds.Quantity * pr.SalePrice
                ELSE ds.Quantity * p.RetailPrice
            END
        ) AS revenue
    FROM DailySales ds
    JOIN Product p ON ds.ProductPID = p.PID
    LEFT JOIN Promotion pr ON ds.ProductPID = pr.ProductPID AND ds.CalendarDate = pr.CalendarDate
    GROUP BY ds.StoreNumber, ds.CalendarDate
) AS store_revenue
JOIN Store s ON store_revenue.StoreNumber = s.StoreNumber
JOIN City ci ON s.CityName = ci.Name AND s.State = ci.State
GROUP BY Year
ORDER BY Year ASC;

-- Report 8 – Membership Trends (part 1: yearly totals)
SELECT 
    YEAR(SignupDate) AS Year,
    COUNT(*) AS MembershipsSold
FROM Membership
GROUP BY Year
ORDER BY Year DESC;

-- Report 8 – Membership Trends (part 2: top/bottom 25 cities per year, UNION)

SELECT 
    s.CityName,
    s.State,
    COUNT(*) AS MembershipsSold
FROM Membership m
JOIN Store s ON m.SignupStoreNumber = s.StoreNumber
WHERE YEAR(m.SignupDate) = ?
GROUP BY s.CityName, s.State
ORDER BY MembershipsSold DESC, s.CityName ASC
LIMIT 25

UNION ALL

SELECT 
    s.CityName,
    s.State,
    COUNT(*) AS MembershipsSold
FROM Membership m
JOIN Store s ON m.SignupStoreNumber = s.StoreNumber
WHERE YEAR(m.SignupDate) = ?
GROUP BY s.CityName, s.State
ORDER BY MembershipsSold ASC, s.CityName ASC
LIMIT 25;

-- Report 8 – Membership Trends (part 3: store-level drill-down for cities with >1 store)
SELECT 
    s.StoreNumber,
    s.StreetAddress,
    s.Zipcode,
    s.CityName,
    s.State,
    COUNT(*) AS MembershipsSold
FROM Membership m
JOIN Store s ON m.SignupStoreNumber = s.StoreNumber
WHERE s.CityName = ? AND s.State = ? AND YEAR(m.SignupDate) = ?
GROUP BY s.StoreNumber, s.StreetAddress, s.Zipcode, s.CityName, s.State;
