from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/')
Db = client['MRECWAI']
Collection= Db['Students']
Collection2=Db['Marks']
doc={  'name':'aa', 
     'class No':'209', 
     'branch':'DS', 
     'year':'3rdyear',
     'courses':['python','ML/DL']}
Collection.insert_one(doc)
markdoc=[{ 'name':'bb', 
     'class No':'209', 
     'branch':'DS', 
     'year':'3rdyear',
     'courses':['python','ML/DL']},
     {  'name':'cc', 
     'class No':'209', 
     'branch':'DS', 
     'year':'3rdyear',
     'courses':['python','ML/DL']
     },
     {  'name':'dd', 
     'class No':'209', 
     'branch':'DS', 
     'year':'3rdyear',
     'courses':['python','ML/DL']
     },
     {  'name':'ee', 
     'class No':'209', 
     'branch':'DS', 
     'year':'3rdyear',
     'courses':['python','ML/DL']
     },
     ]
Collection.insert_many(markdoc)

#to find the student record
results=Collection.find_one({'name':'yashu'})
print(results)



#to update the one student record
#Single condition to verify amd update
updatereco= Collection.update_one(
{'name':'aa'},
{'$set':{'class No':'210'}}
)

updatereco= Collection.update_one(
{'_ id':''},
{'$set':{'class No':'210'}}
)

#multi condition to verify and update
updatereco= Collection.update_one(
{'name':'cc','year': '3rd year'},
{'$set':{'class No':'211'}}
)

#Single condition to verify amd delete   
deleterec=Collection.delete_one({'name':'yashu'})

#multi condition to verify and deleterec
deletereco= Collection.delete_one({'name':'cc','branch': 'DS'})

#delete all records
deleteall = Collection2.delete_many({})

#to find all student record
resultall=Collection.find()
print(resultall)

for stu in resultall:
    print(stu)