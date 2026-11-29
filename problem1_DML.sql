USE company;

SET FOREIGN_KEY_CHECKS = 0;

INSERT INTO DEPARTMENT (Dnumber, Dname, mgr_ssn, mgr_start_date) VALUES
(1, 'Research', '123456789', '2022-01-15'),
(2, 'Administration', '987654321', '2021-06-01'),
(3, 'Development', '456789123', '2023-03-10'),
(4, 'HR', '111223344', '2024-01-10')
ON DUPLICATE KEY UPDATE
    Dname = VALUES(Dname),
    mgr_ssn = VALUES(mgr_ssn),
    mgr_start_date = VALUES(mgr_start_date);

INSERT INTO EMPLOYEE (ssn, fname, lname, bdate, address, gender, salary, super_ssn, Dno) VALUES
('123456789', 'Alice', 'Smith', '1985-04-12', '123 El-Geish St, Alexandria', 'F', 85000.00, NULL, 1),
('987654321', 'Bob', 'Johnson', '1979-11-23', '45 Sidi Gaber, Alexandria', 'M', 95000.00, NULL, 2),
('456789123', 'Charlie', 'Brown', '1990-07-30', '78 Smouha, Alexandria', 'M', 72000.00, NULL, 3),
('111223344', 'Nora', 'Mahmoud', '1992-05-14', '12 Sporting, Alexandria', 'F', 4500.00, '987654321', 4),
('222334455', 'Sam', 'Taylor', '1995-09-21', '88 Gleem, Alexandria', 'M', 2500.00, '123456789', 1)
ON DUPLICATE KEY UPDATE
    fname = VALUES(fname),
    lname = VALUES(lname),
    bdate = VALUES(bdate),
    address = VALUES(address),
    gender = VALUES(gender),
    salary = VALUES(salary),
    super_ssn = VALUES(super_ssn),
    Dno = VALUES(Dno);

INSERT INTO PROJECT (Pnumber, Pname, Plocation, Dno) VALUES
(101, 'AI Document Processing', 'Alexandria', 1),
(102, 'Database Migration', 'Cairo', 2),
(103, 'Cloud Infrastructure', 'Alexandria', 3),
(104, 'Computer Vision Pipeline', 'Alexandria', 1)
ON DUPLICATE KEY UPDATE
    Pname = VALUES(Pname),
    Plocation = VALUES(Plocation),
    Dno = VALUES(Dno);

INSERT INTO WORKS_ON (essn, Pno, hours) VALUES
('123456789', 101, 20.0),
('987654321', 102, 15.0),
('456789123', 103, 25.0),
('222334455', 101, 10.0),
('222334455', 104, 12.5)
ON DUPLICATE KEY UPDATE
    hours = VALUES(hours);

INSERT INTO DEPENDENT (essn, dependent_name, gender, bdate, relationship) VALUES
('123456789', 'Smith', 'F', '2012-03-11', 'Child'),
('987654321', 'Brown', 'M', '2010-08-19', 'Child'),
('222334455', 'Layla', 'F', '2018-01-05', 'Child')
ON DUPLICATE KEY UPDATE
    gender = VALUES(gender),
    bdate = VALUES(bdate),
    relationship = VALUES(relationship);

SET FOREIGN_KEY_CHECKS = 1;