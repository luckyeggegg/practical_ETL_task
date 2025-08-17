# Practical ETL Task

This Repo simulates an ETL task that is similar with the task in the practical industry.

The ETL task follows the SCD - Type 1 and is realized by two tech. stacks:
1. Pure by MS SQL Server (authored by Chao Mu)
2. Python + Snowflake (authored by Yifan Sun)

For the 'MS SQL Server' method, please check the codes and ETL.pdf file in the `./task1/` folder.
For the 'Python + Snowflake' method that reaches the same effects with the 'MS SQL Server' method, please check the codes and README files in the  `./my_solution/` folder.

## .env template
If you adopt the 'Python + Snowflake' method, you will need a `.env` file to store your Snowflake Account information. The template of this `.env` file is:
SNOW_USER=your_snowflake_user
SNOW_PASSWORD=your_password
SNOW_ACCOUNT=your_account
SNOW_WAREHOUSE=COMPUTE_WH
SNOW_DATABASE=MY_DB
SNOW_SCHEMA=PUBLIC
SNOW_ROLE=ACCOUNTADMIN  # optional

## Ongoing workflow
The on-going process workflow is listed as the following graph:
![On-going workflow process](./on_going_workflow.png)


## Further optimization - SCD Type 2
The current design is Dimension Type One.
If the source dimension data contains not only the PK but also some attributes, and we want to track the changes of attributes, we should use Dimension Type Two.
One sample of Dimension Type Two:
![SCD - Type2](./scd_type2.png)

Yellow part is update, and red part is insertion.
When there is a new record coming in, we generate a new record with new SKEY,
Current_Flag = ‘Y’, Start_Date = Current_Date, End_Date = 31/12/9999
When there is a updated record coming in, we also generate a new record with new SKEY
Current_Flag = ‘Y’, Start_Date = Current_Date, End_Date = 31/12/9999; and at same time we
need to update the old record in dimension table with Current_Flag = ‘N’, End_Date =
Current_Date – 1
Therefore, when we populate new records into fact table, we need to put a filter such as
Current_Flag = ‘Y’ in order to get the correct SKEY; if we want to track the history data indimension table for certain days or certain period, we need to put a time range filter such as
EVENT_DATE(or CONTACT_DATE) between Start_Date and End_Date
For example, if in fact table we see a transaction like customer purchased product(P001) on
01/04/2017, by looking at product dimension table, we could find the price that customer
paid at that moment was 800 not 750, although 750 is the current price of P001
