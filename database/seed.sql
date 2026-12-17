-- VolunteerHub - Sample data for the MVP demo and tests
-- Every account's password is: 123456  (stored as a hash, NFR-3)

INSERT INTO Users (user_id, full_name, university_id, email, password_hash, role) VALUES
 (1, 'Registrar Admin', 'A0001',      'admin@aabu.edu.jo',     'pbkdf2:sha256:260000$QaDh7wQfbGdSNMQY$08b154d9ec49639d40aea13740e40d445044feeb2f94fd49e070dfa310bab6f5', 'Admin'),
 (2, 'Dr. Ahmad Saleh', 'S1001',      'ahmad@aabu.edu.jo',     'pbkdf2:sha256:260000$QaDh7wQfbGdSNMQY$08b154d9ec49639d40aea13740e40d445044feeb2f94fd49e070dfa310bab6f5', 'Supervisor'),
 (3, 'Dr. Huda Nasser', 'S1002',      'huda@aabu.edu.jo',      'pbkdf2:sha256:260000$QaDh7wQfbGdSNMQY$08b154d9ec49639d40aea13740e40d445044feeb2f94fd49e070dfa310bab6f5', 'Supervisor'),
 (4, 'Sara Ali',        '2300900001', 'sara@st.aabu.edu.jo',   'pbkdf2:sha256:260000$QaDh7wQfbGdSNMQY$08b154d9ec49639d40aea13740e40d445044feeb2f94fd49e070dfa310bab6f5', 'Student'),
 (5, 'Noor Hasan',      '2300900002', 'noor@st.aabu.edu.jo',   'pbkdf2:sha256:260000$QaDh7wQfbGdSNMQY$08b154d9ec49639d40aea13740e40d445044feeb2f94fd49e070dfa310bab6f5', 'Student'),
 (6, 'Lina Khaled',     '2300900003', 'lina@st.aabu.edu.jo',   'pbkdf2:sha256:260000$QaDh7wQfbGdSNMQY$08b154d9ec49639d40aea13740e40d445044feeb2f94fd49e070dfa310bab6f5', 'Student'),
 (7, 'Rama Yousef',     '2300900004', 'rama@st.aabu.edu.jo',   'pbkdf2:sha256:260000$QaDh7wQfbGdSNMQY$08b154d9ec49639d40aea13740e40d445044feeb2f94fd49e070dfa310bab6f5', 'Student');

INSERT INTO Opportunities (opportunity_id, title, description, location, date, hours_value, capacity, supervisor_id, created_by, status) VALUES
 (1, 'Campus Tree Planting Day', 'Help plant 200 trees around the campus. Tools are provided.', 'University Gardens', '2027-03-10', 4.0, 20, 2, 1, 'Open'),
 (2, 'Blood Donation Campaign',  'Organise donors and help the medical team at the campaign.', 'Medical Center',     '2027-03-15', 3.0, 30, 2, 1, 'Open'),
 (3, 'Library Book Sorting',     'Sort and label donated books for the main library.',         'Main Library',       '2027-03-18', 2.5,  2, 3, 1, 'Full'),
 (4, 'Orphanage Visit',          'Spend the day with children at the local orphanage.',        'Mafraq City',        '2026-11-28', 3.0, 10, 2, 1, 'Closed'),
 (5, 'Food Bank Packing',        'Pack food parcels for families in need.',                    'Charity Food Bank',  '2026-11-20', 2.5, 15, 3, 1, 'Closed');

INSERT INTO Registrations (registration_id, student_id, opportunity_id, status) VALUES
 (1, 4, 1, 'Registered'),   -- Sara: future activity -> can cancel
 (2, 4, 4, 'Registered'),   -- Sara: past activity  -> can submit hours
 (3, 5, 4, 'Completed'),    -- Noor: hours submitted, waiting for Dr. Ahmad
 (4, 4, 5, 'Completed'),    -- Sara: hours approved by Dr. Huda
 (5, 6, 3, 'Registered'),   -- Lina + Rama fill opportunity 3 -> Full
 (6, 7, 3, 'Registered');

INSERT INTO HoursRecords (record_id, registration_id, hours_claimed, status, reviewed_by, reviewed_at) VALUES
 (1, 3, 3.0, 'Submitted', NULL, NULL),
 (2, 4, 2.5, 'Approved',  3,    '2026-11-22 10:00:00');
