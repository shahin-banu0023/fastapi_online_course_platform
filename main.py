from fastapi import FastAPI,Query,Response,status
from pydantic import BaseModel, Field,model_validator
from collections import Counter
from typing import Optional, List
import math
app=FastAPI()

#---Day-1---
#--query-1--
@app.get('/')
def home():
    return {'message':'Welcome to LearnHub Online Courses'}

#--query-2--
courses=[
    {'id':1,"title": "Full Stack Web Development",
        "instructor": "John",
        "category": "Web Dev",
        "level": "Beginner",'price':999,'seats_left':20},
    {'id':2,'title':'Advanced React & Node.js','instructor'
    :'Alice','category':'Web Dev','level':'Advanced','price':799,'seats_left':10},
    {'id':3,'title':'Python for Data Science','instructor':'Bob','category':'Data Science','level':'Intermediate','price':199,'seats_left':7},
    {'id':4,'title':'Machine Learning Fundamentals','instructor'
    :'Jashwanth','category':'Data Science','level':'Beginner','price':499,'seats_left':13},
    {'id':5,'title':'UI/UX Design Basics','instructor'
    :'Pavan','category':'Design','level':'Beginner','price':1499,'seats_left':25},
    {'id':6,'title':'DevOps with Docker & Kubernetes','instructor'
    :'Narayana','category':'DevOps','level':'Intermediate','price':359,'seats_left':19},
]
#--query-11--
class NewCourse(BaseModel):
    title:str=Field(...,min_length=2)
    instructor:str=Field(...,min_length=2)
    category:str=Field(...,min_length=2)
    level:str=Field(...,min_length=2)
    price:int=Field(...,ge=2)
    seats_left:int=Field(...,gt=0)

@app.post('/courses')
def add_course(new_course:NewCourse,response:Response):
    existing_course_titles=[c['title'].lower() for c in courses]
    if new_course.title.lower() in existing_course_titles:
        response.status_code=status.HTTP_400_BAD_REQUEST
        return{'error':'Course with this title is already exists'}
    next_id=max(c['id'] for c in courses)+1
    course={
        'id':next_id,
        'title':new_course.title,
        'price':new_course.price,
        'category':new_course.category,
        'seats_left':new_course.seats_left,
    }
    courses.append(course)
    response.status_code=status.HTTP_201_CREATED
    return{'message':'Course added', 'Course':course}
#--query-12--
@app.put('/courses/{course_id}')
def update_course(
    course_id:int,
    price:int=Query(None,description="Update Price"),
    seats_left:int=Query(None,description='Update Seats of course')
):
    course=find_course(course_id)
    if not course:
        Response.status_code=status.HTTP_404_NOT_FOUND
        return{'error':'Course not found'}
    if seats_left is not None:
        course['seats_left']=seats_left
    if price is not None:
        course['price']=price
    return {'message':'Course updated','Course':course}

#--query-13--
@app.delete('/courses/{course_id}')
def delete_course(course_id:int,response:Response):
    course=find_course(course_id)
    if not course:
        response.status_code=status.HTTP_404_NOT_FOUND
        return{'error':'Course_not_found'}
    courses.remove(course)
    return{'message':f"Course {course['title']} deleted"}
    
@app.get('/courses')
def get_all_courses():
    return {'courses':courses,'total':len(courses),'total_seats_available':sum(course['seats_left'] for course in courses) }

#--query-14--
wishlist=[]
@app.post('/wishlist/add')
def add_to_wishlist(
        student_name:str,
        course_id:int,
):
    course=find_course(course_id)
    if not course:
        'Course not found'
    if not course['seats_left']:
        "Course seats not available"
    if any(w["student_name"] == student_name and w["course_id"] == course_id for w in wishlist):
        return {"error": "Course already in wishlist for this student"}
    wishlist.append({
        "student_name": student_name,
        "course_id": course_id,
        "course_name": course["title"],
        "price": course["price"]
    })
    return {"message": "Course added to wishlist"}
@app.get('/wishlist')
def get_wishlist():
    if not wishlist:
        return{'message':'Wishlist is empty'}
    total_value = sum(item["price"] for item in wishlist)
    return{"wishlist": wishlist, "total_value": total_value}

#--query-15--
@app.delete("/wishlist/remove/{course_id}")
def remove_wishlist_item(
    course_id: int,
    student_name: str
):
    for item in wishlist:
        if item['course_id']==course_id:
            wishlist.remove(item)
            return{'message':f"item{course_id} removed from cart"}
    Response.status_code=status.HTTP_404_NOT_FOUND
    return{
        'error':'Course not in wishlist',
           }
    
#--query-16--
@app.get('/courses/search')
def search_courses(
    keyword:str=Query(...,description='Word to search for'),
):
    keyword = keyword.strip().lower()

    if not keyword:
        return {'message':f"No keyword"}

    matches = []

    for course in courses:
        if (
            keyword in course["title"].lower()
            or keyword in course["instructor"].lower()
            or keyword in course["category"].lower()
        ):
            matches.append(course)

    return {
        "keyword": keyword,
        "total_found": len(matches),
        "courses": matches
    }
    
    #--query-17--
VALID_SORT_FIELDS = {"price", "title", "seats_left"}
VALID_ORDER = {"asc", "desc"}

@app.get("/courses/sort")
def sort_courses(
    sort_by: str = Query("price", description="price | title | seats_left"),
    order: str = Query("asc", description="asc | desc")
):
    sort_by = sort_by.lower()
    order = order.lower()

    #validate parameters
    if sort_by not in VALID_SORT_FIELDS:
        return{'error':"Invalid sort_by. Must be one of {VALID_SORT_FIELDS}"}
    
    if order not in VALID_ORDER:
        return{'error':"Invalid order. Must be one of {VALID_ORDER}"}

    reverse = (order == "desc")
    sorted_courses = sorted(
            courses,
            key=lambda x: x[sort_by] if sort_by != "title" else x[sort_by].lower(),
            reverse=reverse
        )
    return {
        "sort_by": sort_by,
        "order": order,
        "total_courses": len(sorted_courses),
        "courses": sorted_courses
    }

#---query-18--
@app.get("/courses/page")
def paginate_courses(
    page: int = Query(1, ge=1, description="Page number (>=1)"),
    limit: int = Query(3, ge=1, le=100, description="Items per page (1-100)")
):
    total_courses = len(courses)

    if total_courses == 0:
        return {
            "page": page,
            "limit": limit,
            "total_courses": 0,
            "total_pages": 0,
            "courses": []
        }

    # compute total pages
    total_pages = math.ceil(total_courses / limit)

    #validate page range
    if page > total_pages:
        return{'error':f"Page {page} exceeds total pages {total_pages}"}
    # slice indices
    start = (page - 1) * limit
    end = start + limit
    paginated_data = courses[start:end]

    return {
        "page": page,
        "limit": limit,
        "total_courses": total_courses,
        "total_pages": total_pages,
        "courses": paginated_data
    }

#--query-19--
@app.get("/enrollments/search")
def search_enrollments(student_name: str = Query(...)):
    keyword = student_name.strip().lower()

    if not keyword:
        return{'error':"student_name cannot be empty"}
    results = [
        e for e in enrollments
        if keyword in e["student_name"].lower()
    ]

    return {
        "search_term": keyword,
        "total_found": len(results),
        "enrollments": results
    }
@app.get("/enrollments/sort")
def sort_enrollments(order: str = Query("asc")):
    order = order.lower()

    if order not in VALID_ORDER:
        return{'error':"Invalid order. Use 'asc' or 'desc'"}
    reverse = (order == "desc")

    sorted_data = sorted(
        enrollments,
        key=lambda x: x["final_fee"],
        reverse=reverse
    )

    return {
        "sorted_by": "final_fee",
        "order": order,
        "total_enrollments": len(sorted_data),
        "enrollments": sorted_data
    }
@app.get("/enrollments/page")
def paginate_enrollments(
    page: int = Query(1, ge=1),
    limit: int = Query(3, ge=1, le=100)
):
    total = len(enrollments)

    if total == 0:
        return {
            "page": page,
            "limit": limit,
            "total_enrollments": 0,
            "total_pages": 0,
            "enrollments": []
        }

    total_pages = math.ceil(total / limit)

    if page > total_pages:
        return{'error':f"Page {page} exceeds total pages {total_pages}"}
    start = (page - 1) * limit
    end = start + limit

    return {
        "page": page,
        "limit": limit,
        "total_enrollments": total,
        "total_pages": total_pages,
        "enrollments": enrollments[start:end]
    }

#--query-20--
VALID_SORT_FIELDS = {"price", "title"}
VALID_ORDER = {"asc", "desc"}

@app.get("/courses/browse")
def browse_courses(
    keyword: str = Query(None),
    category: str = Query(None),
    level: str = Query(None),
    max_price: float = Query(None, ge=0),
    sort_by: str = Query("price"),
    order: str = Query("asc"),
    page: int = Query(1, ge=1),
    limit: int = Query(3, ge=1, le=100)
):
    result = courses.copy()

    # Keyword search
    if keyword:
        k = keyword.lower()
        result = [
            c for c in result
            if k in c["title"].lower()
            or k in c["category"].lower()
            or k in c["level"].lower()
        ]

    #Category filter
    if category:
        result = [
            c for c in result
            if c["category"].lower() == category.lower()
        ]

    #Level filter
    if level:
        result = [
            c for c in result
            if c["level"].lower() == level.lower()
        ]

    #Price filter
    if max_price is not None:
        result = [
            c for c in result
            if c["price"] <= max_price
        ]

    # Sorting
    sort_by = sort_by.lower()
    order = order.lower()

    if sort_by not in VALID_SORT_FIELDS:
        return{'error':f"Invalid sort_by. Use {VALID_SORT_FIELDS}"}
    if order not in VALID_ORDER:
        return{'error':f"Invalid order. Use {VALID_ORDER}"}
        
    reverse = (order == "desc")

    result = sorted(
        result,
        key=lambda x: x[sort_by] if sort_by != "title" else x[sort_by].lower(),
        reverse=reverse
    )

    #Pagination
    total = len(result)
    total_pages = math.ceil(total / limit) if total > 0 else 0

    if total > 0 and page > total_pages:
        return{'error':f"Page {page} exceeds total pages {total_pages}"}
        
    start = (page - 1) * limit
    end = start + limit
    paginated = result[start:end]

    return {
        "filters": {
            "keyword": keyword,
            "category": category,
            "level": level,
            "max_price": max_price
        },
        "sort": {
            "sort_by": sort_by,
            "order": order
        },
        "pagination": {
            "page": page,
            "limit": limit,
            "total_results": total,
            "total_pages": total_pages
        },
        "courses": paginated
    }

#--query-5
@app.get('/courses/summary')
def get_courses_summary():
    free_courses_count=[c for c in courses if c['price']==0]
    expensive_course=max(courses,key=lambda c:c["price"])
    total_seats=sum(course['seats_left'] for course in courses)
    categories=Counter(c['category'] for c in courses)
    return{
         "total_courses":len(courses),
         "free_courses_count":len(free_courses_count),
         "most_expensive_course":{"name":expensive_course["title"],"price":expensive_course["price"]},
         "all_courses_totla_seats_":total_seats,
         "categories":categories,
    }
#--query-10--
def filter_courses_logic(
    category:str=Query(None),
    level:str=Query(None),
    max_price:int=Query(None),
    has_seats: Optional[bool] = None
)->list[dict]:
    result=courses
    if category is not None:
        result=[c for c in result if c['category']==category]
    if level is not None:
        result=[c for c in result if c['level']==level]
    if max_price is not None:
        result=[c for c in result if c['price']<=max_price]
    if has_seats is not None:
        if has_seats:
            result=[c for c in result if c['seats_left']>0]
        else:
            result=[c for c in result if c['seats_left']==0]
    return result

@app.get('/courses/filter')
def filter_courses(
    category: Optional[str] = Query(None),
    level: Optional[str] = Query(None),
    max_price: Optional[int] = Query(None),
    has_seats: Optional[bool] = Query(None)
):
    filtered = filter_courses_logic(category, level, max_price, has_seats)

    return {
        "count": len(filtered),
        "courses": filtered
    }

#--query--3
@app.get('/courses/{course_id}')
def get_course_by_id(course_id:int):
    for course in courses:
        if course['id']==course_id:
            return {'Course':course}
    return {'error':'Course is not available'}
#--query-4--,--query-6--
class EnrollmentRequest(BaseModel):
    student_name:str=Field(...,min_length=2,max_length=100)
    course_id:int=Field(...,gt=0)
    email:str=Field(...,min_length=5)
    payment_method:str=Field(default="card")
    coupon_code:str=Field(default="")
    gift_enrollment:bool=Field(default=False)
    recipient_name:str=Field(default="")
#--query-9--
@model_validator(mode="after")
def validate_gift(cls, values):
    gift = values.get("gift_enrollment")
    recipient = values.get("recipient_name")

    if gift and not (recipient or "").strip():
        raise ValueError("recipient_name is required when gift_enrollment is True")

    return values

enrollments=[]
enrollment_counter=1
#--query-7--,--query-8--
def find_course(course_id:int):
    for c in courses:
        if c['id']==course_id:
            return c
    return None
def calculate_enrollment_fee(price:int,seats_left:int,coupon_code:str):
    coupon_code=coupon_code.upper().strip()
    if seats_left>5:
        discount=price*0.10
        result=price-(price*0.10)
    if coupon_code=='STUDENT20':
        discount=price*0.20
        result=price-(price*0.20)
    elif coupon_code=='FLAT500':
        discount=500
        result=price-500
    return max(round(discount,2),0),max(round(result,2),0)

@app.post('/enrollments')
def enroll_course(enrollment:EnrollmentRequest):
    global enrollment_counter
    course=next((c for c in courses if c['id']==enrollment.course_id),None)
    if course is None:
        return{'error':'Course not found'}
    if course['seats_left']<=0:
        return{'error':f"{course['title']} course seats are not available"}
     #Calculate Fee
    global final_fee
    final_fee=calculate_enrollment_fee(
    price=course['price'],
    seats_left=course['seats_left'],
    coupon_code=enrollment.coupon_code,
    )
    new_enrollment={
        "enrollment_id":enrollment_counter,
        "student_name":enrollment.student_name,
        "student_email":enrollment.email,
        "course_id":enrollment.course_id,
        "course_title":course["title"],
        "instructor":course['instructor'],
        "original_price":course['price'],
        "final_fee":final_fee  
    }
    
    enrollments.append(new_enrollment)
    enrollment_counter+=1
    course['seats_left']-=1
    discount=calculate_enrollment_fee(price=course['price'],
        seats_left=course['seats_left'],
        coupon_code=enrollment.coupon_code)[0]
    return{
        "message":"Enrollment successful",
        "enrollment":new_enrollment ,
        "discount":discount,
        "final_fee":final_fee,
        "gift":enrollment.gift_enrollment,
        "recipient":enrollment.recipient_name if enrollment.gift_enrollment else None
    }
    
@app.get('/enrollments')
def get_enrollments():
    return {'enrollments':enrollments,'total_enrollments':len(enrollments)}

