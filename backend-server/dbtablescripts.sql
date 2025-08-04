DROP TABLE client;
CREATE TABLE client (
    ID INTEGER PRIMARY KEY,
    IP TEXT,
    PORT INTEGER,
    alive INTEGER NOT NULL
);

DROP TABLE client_file;
CREATE TABLE client_file (
    ID INTEGER,
    file_name STIRNG NOT NULL,
    file_size INTEGER,
    FOREIGN KEY (ID) REFERENCES Client(ID)
);