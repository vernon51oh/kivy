import pyodbc
from pyodbc import DatabaseError
import configparser
from kivy.logger import Logger
from cryptography.fernet import Fernet

storeOnline=''



key= 'p3pmgpdNVj413Xlo3YY01XaNlxao2JccH4-gENVxg1c='

config=configparser.ConfigParser()
config.read('batches.ini')


storeDb=config['databases']['storeDb']
storeDbPass = config['databases']['storeDbPass'].encode()
storeDbUser = config['databases']['storeDbUser']



storeDbPassword = Fernet(key).decrypt(storeDbPass).decode()
Logger.info(f"Connecting to store database {storeDb}")
Logger.info(f"Store online: {storeOnline}")


try:
    storeDB = pyodbc.connect(f'Driver=ODBC Driver 17 for SQL Server;Server={storeDb};UID={storeDbUser};PWD={storeDbPassword}')
   
    Logger.info("Connected to store databases")
    storeOnline = True
except DatabaseError as e:
    print(f"Database error on store database: {e}")
    Logger.error(f"Database error on store database: {e}")
    storeOnlie = False
    
except pyodbc.Error as e:
    print(f"Pyodbc error on store database: {e}")
    Logger.error(f"Pyodbc erroron store database :{e}")
    storeOnline = False
    

except Exception as e:
    print(f"Error: {e}")
    Logger.error(f"Error: {e}")
    storeOnline = False



def Login(username, password):

    try:
        Logger.info("Checking login credentials")
        Logger.info(f"Store online: {storeOnline}")
        cursor = storeDB.cursor()
        print(username, password)
        print(type(username))
        print(type(password))
        cursor.execute(f"SELECT * FROM CLK_Tab WHERE F1126 = '{username}' AND F1141 = '{password}'")
        Logger.info("Checking login credentials Matched")
        for row in cursor:
            return True
    except DatabaseError as e:
        print(f"Database error: {e}")
        Logger.error(f"Database error: {e}")
        return False


def get_access(username):
    try:
        cursor = storeDB.cursor()
        cursor.execute(f"SELECT  F1142 FROM CLK_Tab WHERE F1126 = '{username}'")
        access=cursor.fetchone()
        Logger.info(f"Access level for {username} is {access[0]}")
        return access[0]
    except DatabaseError as e:
        print(f"Database error: {e}")
        Logger.error(f"Database error: {e}")
        return False
        
def checkStoreDb():
    try:
        store = pyodbc.connect(f'Driver=ODBC Driver 17 for SQL Server;Server={storeDb};UID={storeDbUser};PWD={storeDbPassword}')
    
        Logger.info("Connected to store databases")
        storeOnline = True
        return True
    except DatabaseError as e:
        print(f"Database error on store database: {e}")
        Logger.error(f"Database error on store database: {e}")
        storeOnlie = False
        return False
        
    except pyodbc.Error as e:
        print(f"Pyodbc error on store database: {e}")
        Logger.error(f"Pyodbc erroron store database :{e}")
        storeOnline = False
        return False

    except Exception as e:
        print(f"Error: {e}")
        Logger.error(f"Error: {e}")
        storeOnline = False
        return False

# def get_key():
#     try:
#         cursor = storeDB.cursor()
#         cursor.execute(f"SELECT TOP 1 systemID FROM [SMokes].[dbo].[System]")
#         systemID = cursor.fetchone()
#         Logger.debug(f"System ID: {systemID[0]}")
#         return systemID[0]
#     except DatabaseError as e:
#         print(f"Database error: {e}")
#         Logger.error(f"Database error: {e}")
#         return False
class CreateBatch():
    def __init__(self, store_connection):
        self.store = store_connection

    def getBatchNumber(self):
        try:
            cursor = self.store.cursor()
            cursor.execute("SELECT F902 From Sys_tab)")
            batch_number = cursor.fetchone()[0]
            if batch_number is None:
                return 10000
            else:
                return batch_number + 1
        except DatabaseError as e:
            Logger.error(f"Database error while getting batch number: {e}")
            print(f"Error: {e}")
            return None

    def createBatchHeader(self,endDate,startDate, batchName,BatchType,target):
        batch_number = self.getBatchNumber()
        startDate2 = startDate.replace("-", "")
        startDate2Formated =startDate2.format(%Y, %m, %d)
        endDate = endDate.replace("-", "")
        if batch_number is None:
            Logger.error("Failed to get batch number")
            print("Error: Failed to get batch number")
            return
        try:
            cursor = self.store.cursor()
            cursor.execute(f"INSERT INTO Header_Bat VALUES ('{batch_number}','LOCAL','LM,,,,{endDate}2359,{startDate},0000,NULL,CHANGE,{startDate2Formated},{batchName},0,0,{BatchType},NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'{target}',NULL)")
            self.store.commit()
            Logger.info(f"Batch {batchName} created successfully")
        except DatabaseError as e:
            Logger.error(f"Database error while creating batch: {e}")
            print(f"Error: {e}")
            self.store.rollback()

class UpdateBatch():
    def __init__(self, store_connection):
        self.store = store_connection
   
   

        # except Exception as e:
        #     Logger.error(f"Error inserting counts into DailyCounts table: {e}")
        #     print(f"Error: {e}")
        #     storeDB.rollback()


    # F902	F903	F901	F904	F905	F906	F907	F908	F909	F910	F911	F912	F913	F914	F915	F916	F917	F918	F919	F920	F921	F922	F930	F931	F932	F1000	F933
00000600	LOCAL	LM				2025-08-03 00:00:00.000	2359	2025-06-30 00:00:00.000	0000	NULL	CHANGE	20250630 Stag OH Discount		122	FDISC_BAT	NULL	NULL	NULL					NULL		STAG	NULL