import streamlit as st
import requests
import pandas as pd 
from streamlit_option_menu import option_menu
import sqlite3

st.title("HARVARD DATABASE")
conn = sqlite3.connect("mydb.db")
cursor = conn.cursor()

api_key = "7dade4e8-1f83-4ac4-b5ee-a1cc73888215"
url = "https://api.harvardartmuseums.org/object"
def create_tables():
    cursor.execute("""create table if not exists artifacts_metadata (
                    id integer primary key,
                    title text,
                    culture text,
                    century text,
                    period text,
                    division text,
                    medium text,
                    dimensions varchar(75),
                    dept text,
                    description text,
                    classification text,
                    accessionyear integer,
                    accessionmethod text
)""")
    cursor.execute("""create table if not exists artifacts_media(
                    object_id integer,
                    image_count int,
                    media_count int,
                    color_count int,
                    rank int,
                    datebegin int,
                    dateend int,
                    FOREIGN KEY(objectid)REFERENCES artifacts_metadata(id)

)""")
    cursor.execute("""create table if not exists artifacts_colors(
                  object_id integer,
                  color text,
                  spectrum text,
                  hue text,
                  percent REAL,
                  css  text,
                  FOREIGN KEY(objectid)REFERENCES artifacts_metadata(id)
)""")


create_tables()

# ------------------------------------------------------------------------Data Collection per class-----------------------------------------------------------------#

def classes(api_key,class_name):
    all_records = []


    for page in range(1, 26):
        params = {
            "apikey": api_key,
            "size": 100,
            "page": page,
            "hasimage": 1,
            "classification": class_name
        }

        response = requests.get(url, params=params)

        data = response.json()
        records = data.get('records', [])
        all_records.extend(records)

        return all_records

# Collecting metadata, media and color details

def artifacts_details(records):

      artifacts = []
      media = []
      colors = []

      for i in records:
          artifacts.append(dict(
              id = i['id'],
              title = i['title'],
              culture = i['culture'],
              century = i['century'],
              period = i.get('period'),
              division = i['division'],
              medium = i.get('medium'),
              dimensions = i.get("dimensions"),
              dept = i.get("department"),
              description = i.get('description'),
              classification = i['classification'],
              accessionyear = i['accessionyear'],
              accessionmethod= i['accessionmethod']
                          ))

          media.append(dict(
              object_id = i['object_id'],
              image_count = i['image_count'],
              media_count = i['media_count'],
              color_count = i['color_count'],
              rank = i['rank'],
              datebegin = i['datebegin'],
              dateend = i['dateend']

          ))

          sub_list = i['colors']
          for j in sub_list:
              colors.append(dict(
                  objectid = i['object_id'],
                  color = j.get('color'),
                  spectrum = j.get('spectrum'),
                  hue = j['hue'],
                  percentage = j['percent'],
                  css = j['css']

              ))


      return artifacts,media,colors

# ----------------------------------------------------------------------------------Data Insertion -------------------------------------------------------------------#

def insert_values(arti,med,col):
      insert_meta = """insert into artifacts_metadata values(?,?,?,?,?,?,?,?,?,?,?,?,?)"""
      insert_media = """insert into artifacts_media values(?,?,?,?,?,?,?)"""
      insert_col  = """insert into artifacts_colors values(?,?,?,?,?,?)"""

      for i in arti:
          values1 = (i['id'], i['title'], i['culture'],i['century'], i['period'], i['division'], i['medium'], i['dimensions'], i['dept'], i['description'], i['classification'], i['accessionyear'], i['accessionmethod'])
          cursor.execute(insert_meta,values1)

      for i in med:
          values2 = (i['object_id'], i['image_count'], i['media_count'], i['color_count'], i['rank'], i['datebegin'], i['dateend'])
          cursor.execute(insert_media,values2)

      for i in col:
          values3 = (i['object_id'], i['color'], i['spectrum'], i['hue'], i['percentage'], i['css'])
          cursor.execute(insert_col,values3)

      conn.commit()

#---------------------------------------------------------------------------- Streamlit UI ----------------------------------------------------------------------------#

st.set_page_config(layout="wide")



st.markdown("<h1 style='text-align: center; color: black;'>🎨🏛️ Harvard’s Artifacts Collection</h1>", unsafe_allow_html=True)




classification = st.text_input("Enter a classification:") # Coins
button = st.button("Collect data")
menu = option_menu(None,["Select Your Choice","Migrate to SQL","SQL Queries"], orientation="horizontal")




if button:
    if classification != '':
        records = classes(api_key,classification)
        arti ,med,col = artifacts_details(records)
        c1,c2,c3 = st.columns(3)
        with c1:
              st.header("Metadata")
              st.json(arti)
        with c2:
              st.header("Media")
              st.json(med)
        with c3:
              st.header("Colours")
              st.json(col)

    else:
          st.error("Kindly enter a classification")



if menu == 'Migrate to SQL':

        cursor.execute("select distinct(classification) from artifacts_metadata")
        result = cursor.fetchall()
        classes_list = [i[0] for i in result]


        st.subheader("Insert the collected data")
        if st.button("Insert"):
          if classification not in classes_list:

                records = classes(api_key,classification)
                arti,med,col = artifacts_details(records)
                insert_values(arti,med,col)
                st.success("Data Inserted successfully")

                st.header("Inserted Data:")
                st.divider()

                st.subheader("Artifacts Metadata")
                cursor.execute("select * from artifacts_metadata")
                result1 = cursor.fetchall()
                columns = [i[0] for i in cursor.description]
                df1 = pd.DataFrame(result1,columns=columns)
                st.dataframe(df1)

                st.subheader("Artifacts Media")
                cursor.execute("select * from artifacts_media")
                result2 = cursor.fetchall()
                columns = [i[0] for i in cursor.description]
                df2 = pd.DataFrame(result2,columns=columns)
                st.dataframe(df2)

                st.subheader("Artifacts Colors")
                cursor.execute("select * from artifacts_colors")
                result3 = cursor.fetchall()
                columns = [i[0] for i in cursor.description]
                df3 = pd.DataFrame(result3,columns=columns)
                st.dataframe(df3)
          else:
            st.error("Classification already exists!! Kindly try a different class ! ")




elif menu == "SQL Queries":

        option = st.selectbox("Queries",
                 ("1 .List all artifacts from the 16th century belonging to Flemish culture.",
                  "2.What are the unique cultures represented in the artifacts?",
                  "3.List all artifacts from the American culture",
                  "4.List artifact titles ordered by accession year in descending order.",
                  "5.How many artifacts are there per department?",
                  "6.Which artifacts have more than 1 image?",
                  "7.What is the average rank of all artifacts?",
                  "8.Which artifacts have a higher colorcount than mediacount?",
                  "9.List all artifacts created between 1500 and 1600.",
                  "10.How many artifacts have no media files?",
                  "11.What are all the distinct hues used in the dataset?",
                  "12.What are the top 5 most used colors by frequency?",
                  "13.What is the average coverage percentage for each hue?",
                  "14.List all colors used for a given artifact ID.",
                  "15.What is the total number of color entries in the dataset?",
                  "16.List artifact titles and hues for all artifacts belonging to the Byzantine culture.",
                  "17.List each artifact title with its associated hues.",
                  "18.Get artifact titles, cultures, and media ranks where the period is not null.",
                  "19.Find artifact titles ranked in the top 10 that include the color hue Grey.",  
                  "20.How many artifacts exist per classification, and what is the average media count for each?"),index =None,placeholder="Select a query")





        if option == "1 .List all artifacts from the 16th century belonging to Flemish culture.":
            cursor.execute("""select * from artifacts_metadata where century = '16th century' and culture = 'Flemish' """)
            result = cursor.fetchall()
            df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
            st.dataframe(df)



        elif option == "2.What are the unique cultures represented in the artifacts?":
           cursor.execute("""select distinct(culture) from artifacts_metadata""")
           result = cursor.fetchall()
           df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
           st.dataframe(df)


        elif option == "3.List all artifacts from the American culture":
           cursor.execute("""SELECT id, title, culture, period, century
FROM artifacts_metadata
WHERE culture = 'American';""")
           result = cursor.fetchall()
           df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
           st.dataframe(df)

        elif option == "4.List artifact titles ordered by accession year in descending order.":
             cursor.execute("""SELECT title, accessionyear
FROM artifacts_metadata
ORDER BY accessionyear DESC;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

            
        elif option == "5.How many artifacts are there per department?":
            cursor.execute("""SELECT dept, COUNT(*) AS artifact_count
FROM artifacts_metadata
GROUP BY dept
ORDER BY artifact_count DESC;""")
            result = cursor.fetchall()
            df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
            st.dataframe(df)


        elif option == "6.Which artifacts have more than 1 image?": 
             cursor.execute("""SELECT object_id,image_count
FROM artifacts_media 
WHERE image_count > 1;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)


        elif option == "7.What is the average rank of all artifacts?":
             cursor.execute("""SELECT AVG(rank) AS average_rank
FROM artifacts_media;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

        elif option == "8.Which artifacts have a higher colorcount than mediacount?":
             cursor.execute("""SELECT  object_id from artifacts_media
WHERE color_count > media_count;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

        elif option == "9.List all artifacts created between 1500 and 1600.":
             cursor.execute("""SELECT a.id, a.title, m.datebegin, m.dateend
FROM artifacts_metadata a
JOIN artifacts_media m ON a.id = m.object_id
WHERE m.datebegin >= 1500 AND m.dateend <= 1600;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

        elif option =="10.How many artifacts have no media files?":
             cursor.execute("""SELECT COUNT(*) AS artifacts_without_media
FROM artifacts_media
WHERE media_count = 0 OR media_count IS NULL;
""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

        elif option ==  "11.What are all the distinct hues used in the dataset?":
             cursor.execute("""SELECT DISTINCT hue
FROM artifacts_colors
WHERE hue IS NOT NULL;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

        elif option == "12.What are the top 5 most used colors by frequency?":
             cursor.execute("""SELECT color, COUNT(*) AS frequency
FROM artifacts_colors
GROUP BY color
ORDER BY frequency DESC
LIMIT 5;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

        elif option ==  "13.What is the average coverage percentage for each hue?":
             cursor.execute("""SELECT hue, AVG(percentage) AS avg_coverage
FROM artifacts_colors
WHERE hue IS NOT NULL
GROUP BY hue
ORDER BY avg_coverage DESC;
""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)
            
        elif option == "14.List all colors used for a given artifact ID.":
             cursor.execute("""SELECT color, spectrum, hue, percentage, css
FROM artifacts_colors
WHERE object_id = object_id;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

        elif option == "15.What is the total number of color entries in the dataset?":
             cursor.execute("""SELECT COUNT(*) AS total_colors FROM artifacts_colors;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

        elif option == "16.List artifact titles and hues for all artifacts belonging to the Byzantine culture.":
             cursor.execute("""SELECT a.title, c.hue
FROM artifacts_metadata a
JOIN artifacts_colors c ON a.id = c.object_id
WHERE a.culture = 'Byzantine'; """)
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

        elif option == "17.List each artifact title with its associated hues.":
             cursor.execute("""SELECT a.title, GROUP_CONCAT(c.hue, ', ') AS hues
FROM artifacts_metadata a
JOIN artifacts_colors c ON a.id = c.object_id
GROUP BY a.title
ORDER BY a.title;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

        elif option == "18.Get artifact titles, cultures, and media ranks where the period is not null.":
             cursor.execute("""SELECT a.title, a.culture, m.rank
FROM artifacts_metadata a
JOIN artifacts_media m ON a.id = m.object_id
WHERE a.period IS NOT NULL;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

        elif option == "19.Find artifact titles ranked in the top 10 that include the color hue Grey.":
             cursor.execute("""SELECT a.title, m.rank, c.hue
FROM artifacts_metadata a
JOIN artifacts_media m ON a.id = m.object_id
JOIN artifacts_colors c ON a.id = c.object_id
WHERE c.hue = 'Grey'
ORDER BY m.rank ASC
LIMIT 10;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

        elif option == "20.How many artifacts exist per classification, and what is the average media count for each?":
             cursor.execute(""" SELECT a.classification, COUNT(*) AS artifact_count, AVG(m.media_count) AS avg_media_count
FROM artifacts_metadata a
JOIN artifacts_media m ON a.id = m.object_id
GROUP BY a.classification
ORDER BY artifact_count DESC;""")
             result = cursor.fetchall()
             df = pd.DataFrame(result,columns = [i[0] for i in cursor.description])
             st.dataframe(df)

