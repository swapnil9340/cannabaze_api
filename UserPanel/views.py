from django.db.models import Sum
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status,generics, permissions
from AdminPanel.models import *
from AdminPanel.serializer import * 
from VendorPanel.serializer import *
from django.shortcuts import get_object_or_404
from AdminPanel.tokens import create_jwt_pair_for_user
from rest_framework.permissions import IsAuthenticated
from Ecommerce.settings import EMAIL_HOST, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD, EMAIL_PORT
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.hashers import make_password
import requests,smtplib,random
from rest_framework_simplejwt.tokens import RefreshToken   
from .serializer import *
from .ordercheck import sendmailoforderdetailsVendor,sendmailoforderdetailsCustomer,sendmailoforderdetailsAdmin
from datetime import datetime as dt

class Login(APIView): 
    permission_classes = (permissions.AllowAny,)
    def post(self, request, format=None):
        try:
            email = request.data.get("email")
            password = request.data.get("password")
            if email:
                if password:
                    user=User.objects.filter(email=email).filter(user_type= "Customer").filter(status="Active").first()
                    if user:
                        z=user.check_password(password)
                        if z:
                            if user:
                                if user is not None :
                                    tokens = create_jwt_pair_for_user(user)
                                    response = {"message": "Login Successfull", "tokens": tokens}
                                    return Response(data=response, status=status.HTTP_200_OK)
                                else:
                                    return Response(data={"message": "Invalid email or password"},status=status.HTTP_400_BAD_REQUEST)
                            else:
                                return Response({"error":"Customer Not Register"},status=status.HTTP_400_BAD_REQUEST)
                        else:
                            return Response({"error": "Password not Match"}, status=status.HTTP_400_BAD_REQUEST)
                    else:
                        return Response({"error": "User Not Found"}, status=status.HTTP_400_BAD_REQUEST)
                else:
                    return Response({"error": "Enter the valid Password"}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({"error": "Enter the valid Email"}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



EmailBody='''

     <div>
        <h4 style="color:#4e4e4e;font-size:13px;font-weight: 400;">Dear {username},
        </h4>
 
         <h4 style="color:#4e4e4e;font-size:13px;font-weight: 400;">You've requested a Forget password for your WeedX.io account. To ensure the security of your account, please use the provided One-Time Password (OTP) to reset your password:</h4>
             <h4 style="color:#4e4e4e;font-size:13px;font-weight: 400;background-color: yellow; display: inline;"> <b> Your One Time Password (OTP) is : {otp}</b></h4>
             <h4 style="color:#4e4e4e;font-size:13px;font-weight: 400;"> This OTP is valid for a single session. If you did not initiate this forget password or have any concerns, please contact our support team immediately.
            </h4>
         <h4 style="color:#4e4e4e;font-size:13px;font-weight: 400;"> Thank you for choosing WeedX.io. We're dedicated to ensuring the safety of your account and providing a seamless experience.
        </h4>
         <h4 style="color:#4e4e4e;font-size:13px;font-weight: 400;">Contact Information:
        </h4>
         <h4 style="color:#4e4e4e;font-size:13px;font-weight: 400;margin: 4px;">  Phone:  <a  style="color:#0084ff;font-size:13px;font-weight: 500;"  href="tel:+1 (209) 655-0360">+1 (209) 655-0360</a></h4>
             <h4 style="color:#4e4e4e;font-size:13px;font-weight: 400;margin: 4px;"> Email: <a  style="color:#0084ff;font-size:13px;font-weight: 500;"  href="mailto:info@weedx.io">info@weedx.io</a></h4>
         <h4 style="color:#4e4e4e;font-size:13px;font-weight: 400;margin: 4px;">  Website: <a  style="color:#0084ff;font-size:13px;font-weight: 500;"  href="https://cannabaze.com/">  WeedX.io</a></h4>
 
             <h4 style="color:#4e4e4e;font-size:13px;font-weight: 400;margin: 4px; margin-top: 12px;"> Best regards,</h4>
             <h4 style="color:#4e4e4e;font-size:13px;font-weight: 400;margin: 4px;"> The WeedX.io Team </h4>
     </div>
     '''

def send_OneToOneMail(to_emails='',from_email=''):
    Otp = random.randint(1000, 9999)
    user = User.objects.filter(email=to_emails).filter(status='Active').filter(user_type="Customer").first()
    user.otp = Otp
    user.save()
    email_from = EMAIL_HOST_USER
    password = EMAIL_HOST_PASSWORD
    email_message = MIMEMultipart()
    email_message['From'] = from_email
    email_message['To']=to_emails
    username=user.username
    email_message['Subject'] = f'WeedX.io Forget password - {username} , Secure Your Account!'
    email_message.attach(MIMEText(EmailBody.format(username=user.username,otp=str(Otp)), "html"))
    email_string = email_message.as_string()
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(email_from, password)
        server.sendmail(email_from, to_emails, email_string)


class ForgetPasswordAPI(APIView):
    serializer_class = ChangePasswordSerializer
    model = User

    def get_object(self, queryset=None):
        try:
            obj = self.request.user
            return obj
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self, request, *args, **kwargs):
        try:
            self.object = self.get_object()
            serializer = ChangePasswordSerializer(data=request.data)
            if serializer.is_valid():
                email = serializer.validated_data['email']
                user=User.objects.filter(email=email).filter(status='Active').filter(user_type="Customer").first()
                if user.user_type=="Customer":
                    send_OneToOneMail(
                        from_email='smtpselnox@gmail.com', to_emails=email)
                    response = {
                        'status': 'success',
                        'code': status.HTTP_200_OK,
                        'message': 'mail sent successfully',
                        'data': {"Otp_Sent_To": email}
                    }

                    return Response(response)
                else:
                    return Response({"message": "Not A Customer"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            else:
                return Response({"message": "Something Goes Wrong"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class ValidateOTPForgetPassword(APIView):
    def post(self,request=None):
        try:
            email=request.data.get("email")
            otp=request.data.get("otp")
            user=User.objects.filter(email=email).filter(status='Active').filter(user_type="Customer").first()
            if not user:
                return Response({
                    'message': 'Something goes wrong',
                    'data': 'invalid Email'
                },status=status.HTTP_400_BAD_REQUEST)
            if user.otp != int(otp):
                return Response({
                    'message': 'Something goes wrong',
                    'data': 'invalid Otp'
                },status=status.HTTP_400_BAD_REQUEST)
            if user.otp == int(otp):
                return Response({
                    "message":"Otp matched",
                    "data":"OTP matched SuccessFully"
                },status=status.HTTP_202_ACCEPTED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

class VerifyOtpForgetPassword(APIView):
    def post(self, request):
        try:
            email=request.data.get("email")
            password=request.data.get("password")
            user = User.objects.filter(email=email).filter(status='Active').filter(user_type="Customer").first()
            serializer = PasswordReseetSerializer(user, data=request.data, partial=True)
            if serializer.is_valid():
                if not user:
                    return Response({
                        'message': 'Something goes wrong',
                        'data': 'invalid Email'
                    },status=status.HTTP_400_BAD_REQUEST)
               
                if len(password) > 5:
                    email=User.objects.filter(email=email).filter(status='Active').filter(user_type="Customer").first()
                    email.set_password(password)
                    email.save()
                    return Response({
                        'message': 'Password is Update',
                    },status=status.HTTP_202_ACCEPTED)
                else:
                    return Response({
                        'message': 'Password must be Strong',
                    },status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Get User API


class UserAPI(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated,]
    serializer_class = UserSerializer

    def get_object(self):
        try:
            return self.request.user
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# Class based view to register user
class RegisterAPI(generics.GenericAPIView):
    serializer_class =RegisterSerializer

    def post(self, request, *args, **kwargs):
        try:
            username = request.data.get("username")
            email = request.data.get("email")
            password = request.data.get("password")
            Gender = request.data.get("Gender")
            DateOfBirth = request.data.get("DateOfBirth")
            if username:
                if email:
                    if password:
                       
                        serializer = RegisterUserSerializer(data=request.data,partial=True)
                        user = User.objects.filter(email=email).filter(user_type="Customer").filter(status='Active')
                        username = User.objects.filter(username=username).filter(user_type="Customer").filter(status='Active')
                        if user.exists():
                            if username.exists():
                                return Response({"username": "Username is already Registered"},status=status.HTTP_400_BAD_REQUEST)
                            else :
                                return Response({"email": "Email is already Registered"},status=status.HTTP_400_BAD_REQUEST)

                        else:
                            serializer = RegisterUserSerializer(data=request.data,partial=True)
                            if serializer.is_valid():
                                user = serializer.save()

                                return Response({"message": "User add Successfully"},status=status.HTTP_200_OK)
                            else:
                                return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
                    
                    else:
                        return Response("Enter the Valid password",status=status.HTTP_400_BAD_REQUEST)
	
                else:
                    return Response("Enter the Valid email",status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response("Enter the Valid User-name",status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class ResetPassword(APIView):
    serializer_class = PasswordReseetSerializer
    model = User
    permission_classes = (IsAuthenticated,)

    def get(self, queryset=None):
        try:
            obj = self.request.user
            return obj
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self, request, *args, **kwargs):
        try:
            self.object = self.get()
            serializer = PasswordReseetSerializer(data=request.data)

            if serializer.is_valid():
                if not self.object.check_password(serializer.data.get("old_password")):
                    return Response({"old_password": ["Wrong password."]}, status=status.HTTP_400_BAD_REQUEST)
                self.object.set_password(serializer.data.get("new_password"))
                self.object.save()
                response = {
                    'status': 'success',
                    'code': status.HTTP_200_OK,
                    'message': 'Password updated successfully'
                }

                return Response(response)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




#Category Api
class GetCategories(APIView):

    def get(self, request, format=None):
        try:
            User = Category.objects.filter(Status="Active")
            serialize = Serializer_Category(User, many=True)
            
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
#SubCategory filter according to Category    

class GetSubCategory(APIView):
    def get(self,request,id=None):
        try:
            User = SubCategory.objects.filter(category_id=id)
            active=User.filter(Status="Active")
            serializer = Serializer_SubCategory(active,many=True)
            
            return Response({"status": "success", "data":serializer.data}, status.HTTP_200_OK)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
#Stores 
class GetStores(APIView):

    def get(self, request, format=None):
        try:
            User = Stores.objects.filter(Status="Active")
            serialize = Serializer_Store(User, many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
#Product
class GetProduct(APIView):

    def get(self, request, format=None):
        try:
            User = Product.objects.select_related().all()
            serialize = Serializer_Product(User, many=True)
            
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

#All Product by Category

class ProductByCategory(APIView):
    def post(self, request, id=None):
        try:
            # Extract data from the request
            Country = request.data.get("Country")
            State = request.data.get("State")
            City = request.data.get("City")
            limit = request.data.get("limit", Product.objects.filter(Sub_Category_id=id, Status="Active").count())
            
            # Define a base filter for the product status and category
            base_filter = Q(Status="Active") & Q(Sub_Category_id__category_id=id)
            delivery_stores = None  # This will hold the filtered product results

            # Step 1: Filter by City, State, and Country if City is provided
            if City:
                location_filter = Q(Store_id__City=City) & Q(Store_id__State=State) & Q(Store_id__Country=Country)
                delivery_stores = Product.objects.filter(location_filter & base_filter).order_by('-created_by')[:limit]

            # Step 2: If City is empty or no results, try filtering by State and Country
            if not delivery_stores.exists() and State:
                location_filter = Q(Store_id__State=State) & Q(Store_id__Country=Country)
                delivery_stores = Product.objects.filter(location_filter & base_filter).order_by('-created_by')[:limit]

            # Step 3: If State is empty or no results, try filtering by Country only
            if not delivery_stores.exists() and Country:
                location_filter = Q(Store_id__Country=Country)
                delivery_stores = Product.objects.filter(location_filter & base_filter).order_by('-created_by')[:limit]

            # Step 4: If no results are found, return a message indicating no delivery in the area
            if not delivery_stores.exists():
                return Response("No Product Found")

            # Serialize the resulting products and return the response
            serialize = Serializer_Product(delivery_stores, many=True)
            return Response(serialize.data)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ProductBySubCategory(APIView):
    def post(self,request,id=None):
        try:
            Country=request.data.get("Country")
            State=request.data.get("State")
            City=request.data.get("City")
            if City or State or Country:
                user=Product.objects.filter(Sub_Category_id=id).filter(Status="Active").filter(Store_id__City=City)
                if len(user)!=0:
                    serialize = Serializer_Product(user, many=True)
                    return Response(serialize.data)
                else:
                    User1 = Product.objects.filter(Sub_Category_id=id).filter(Status="Active").filter(Store_id__State=State) 
                    if len(User1)!=0:
                        serialize1 = Serializer_Product(User1, many=True)
                        return Response(serialize1.data)
                    else:
                        User2 = Product.objects.filter(Sub_Category_id=id).filter(Status="Active").filter(Store_id__Country=Country)
                        serialize2 = Serializer_Product(User2, many=True)
                        return Response(serialize2.data)
            else:
                return Response("No Product Found")
                
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class StoreByCities(APIView):
    def get(self,request,id=None):
        try:
            store=Stores.objects.filter(City_id=id)
            active=store.filter(Status="Active")
            if active:
                serialize=Serializer_Store(active,many=True)
                return Response(serialize.data,status=status.HTTP_200_OK)
            else:
                return Response("No Active Store in Your City",status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
class StoreByCities(APIView):
    def get(self,request,id=None):
        try:
            store=Stores.objects.filter(City_id=id)
            active=store.filter(Status="Active")
            if active:
                serialize=Serializer_Store(active,many=True)
                return Response(serialize.data,status=status.HTTP_200_OK)
            else:
                return Response("No Active Store in Your City",status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

class GetNews(APIView):
    def get(self, request, format=None):
        try:
            z = []
            User = News.objects.filter(Status="Active").order_by('-id')[:7]
            serialize = Serializer_News(User, many=True).data
            for i in serialize:
                description = i["Description"]
                # Attempt to split by '</p>'
                if '</p>' in description:
                    description = description.split('</p>')[0]
                else:
                    # Fallback to a shorter substring or the full description
                    description = description[:200]  # Example: take the first 200 characters

                response = {
                    "Category": i["Category_id"],
                    "CategoryName": i["category_name"],
                    "id": i["id"],
                    "Title": i["Title"],
                    "Description":description,
                    "username": i["username"],
                    "Image": i["Image"],
                    "Publish_Date": i["Publish_Date"],
                    "ViewCount": i["ViewCount"]
                }
                z.append(response)
            z = sorted(z, key=lambda x: x["id"], reverse=True)
            return Response(z)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetNewsWithID(APIView):
    def post(self, request, format=None):
        try:
            # Retrieve data from the request body
            category_id = request.data.get('category')
            limit = request.data.get('limit', 10)  # Default limit to 10 if not provided
            
            # Filter News by Category_id if provided
            news_queryset = News.objects.filter(Status="Active")
            if category_id:
                news_queryset = news_queryset.filter(Category_id=category_id)

            # Annotate the queryset with counts for likes and comments
            news_queryset = news_queryset.annotate(
                likeCount=Count('bloglike'),
                commentCount=Count('blogcomment')
            ).order_by('-id')[:limit]
            
            # Serialize the filtered News queryset
            serialize = Serializer_News(news_queryset, many=True).data
            z = []
            for i in serialize:
                description = i["Description"].split('</p>')[0] if i["Description"] else ""
                response = {
                    "Category": i["Category_id"],  # Adjust this field based on your serializer
                    "CategoryName": i.get("category_name"),  # Use get to avoid KeyError if the key doesn't exist
                    "id": i["id"],
                    "Title": i["Title"],
                    "Description": description,
                    "username": i["username"],
                    "Image": i["Image"],
                    "Publish_Date": i["Publish_Date"],
                    "likeCount": i.get("likeCount", 0),  # Use get to avoid KeyError, defaulting to 0
                    "commentCount": i.get("commentCount", 0),  # Default to 0 if not present
                    "ViewCount": i["ViewCount"]
                }
                z.append(response)

            return Response(z)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class GetAllDispensaries(APIView):
    def post(self, request, format=None):
        try:
            Country = request.data.get("Country")
            State = request.data.get("State")
            City = request.data.get("City")
            limit = request.data.get("limit", Stores.objects.filter(Store_Type="dispensary").count())

            # Base filter for active dispensaries
            base_filter = Q(Store_Type="dispensary") & Q(Status="Active")
            delivery_stores = Stores.objects.none()  # Default to an empty queryset

            # Step 1: If City is provided, filter by City, State, and Country
            if City:
                location_filter = Q(City=City) & Q(State=State) & Q(Country=Country)
                delivery_stores = Stores.objects.filter(location_filter & base_filter)[:limit]

            # Step 2: If no stores were found, try filtering by State and Country
            if not delivery_stores.exists() and State:
                location_filter = Q(State=State) & Q(Country=Country)
                delivery_stores = Stores.objects.filter(location_filter & base_filter)[:limit]

            # Step 3: If still no stores found, try filtering by Country only
            if not delivery_stores.exists() and Country:
                location_filter = Q(Country=Country)
                delivery_stores = Stores.objects.filter(location_filter & base_filter)[:limit]

            # Step 4: If no stores were found in all the above cases
            if not delivery_stores.exists():
                return Response("No dispensary in your Area", status=status.HTTP_400_BAD_REQUEST)

            # If stores are found, serialize and return the data
            serialize = Serializer_Store(delivery_stores, many=True)
            return Response(serialize.data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


        
class GetAllDelivery(APIView):
    def get(self,request,format=None):
        try:
            user = Stores.objects.filter(Store_Type="delivery")
            active=user.filter(Status="Active")
            if active:
                serialize=Serializer_Store(user,many=True)
                return Response(serialize.data,status=status.HTTP_200_OK)
            else:
                return Response("No Available Delivery",status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        


class GetDispensaryByid(APIView):
    def get(self,request,id=None):
        try:
            store=Stores.objects.filter(id=id)
            dispensary=store.filter(Store_Type='dispensary')
            if store:
                serialize=Serializer_Store(dispensary,many=True)
                return Response(serialize.data,status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




class SortingFilter(APIView):
    def get(self,request,id=None):
        try:
            
            product=Product.objects.filter(Store_id=id).filter(Status="Active").order_by("Product_Name")
            serialize=Serializer_Product(product,many=True)
            return Response(serialize.data,status=status.HTTP_200_OK)
        except Exception as e:
             return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ProductAccordingToDispensaries(APIView):
    def get(self,request,id=None):
        try:
            product=Product.objects.filter(Store_id=id).filter(Status="Active")    
            serialize=Serializer_Product(product,many=True)
            return Response(serialize.data,status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error':str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)




class GetProductById(APIView):
    def get(self,request,id=None):
        try:
            product=Product.objects.filter(id=id)
            serialize=Serializer_Product(product,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




from VendorPanel.serializer import *

class CategoryOnProduct(APIView):
    # permission_classes=[IsAuthenticated]
    def get(self,request):
        try:
            product=Product.objects.filter(Status="Active")
            serialize=Serializer_CategoryinProduct(product,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error':str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetStrainType(APIView):
    def post(self,request):
        try:
            user=request.data.get("type")
            product=Product.objects.filter(strain=user).filter(Status="Active")
            serialize=Serializer_Product(product,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
from .serializer import *      
class GetFilterBrand(APIView):
    def get(self,request):
        try:
            product=Brand.objects.filter(Status="Active")
            serialize=Serializer_FilterBrand(product,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
class GetProductbyBrand(APIView):
    def get(self,request,id=None):
        try:
            product=Product.objects.filter(Brand_id=id).filter(Status="Active")
            serialize=Serializer_Product(product,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class GetAddtocart(APIView):
    permission_classes_by_action = [IsAuthenticated]

    def get(self, request, format=None):
        try:
            a=[]
            User = AddtoCart.objects.filter(created_by=request.user)
            for i in User:
                image=ProductImage.objects.filter(product=i.Product_id).first()
                product=ProductWeight.objects.filter(product_id=i.Product_id).first()
                for j in product.Price:
                    if j["id"]==i.Price["id"]:
                        if i.Brand_Id !=None and i.Image_id != None:
                            response={"id":i.id,"username":i.created_by.username,"StoreName":i.Store_id.Store_Name,"ProductName":i.Product_id.Product_Name,"Image":image.image.url,
                                    "StoreDelivery":i.Store_id.Delivery,"StorePickup":i.Store_id.StoreFront,"StoreCurbsidePickup":i.Store_id.CurbSide_Pickup,"StoreAddress":i.Store_id.Store_Address,
                                    "StoreHours":i.Store_id.Hours,"StoreCurbSidePickupHours":i.Store_id.CurbSidePickupHours,"SubcategoryName":i.Sub_Category_id.name,"Cart_Quantity":i.Cart_Quantity,
                                    "Price":j,"TotalPrice":i.TotalPrice,"category":i.category,"created_by":i.created_by.id,"Product_id":i.Product_id.id,"Store_id":i.Store_id.id,"Image_id":i.Image_id.id,
                                    "Brand_Id":i.Brand_Id.id,"Sub_Category_id":i.Sub_Category_id.id,"Country":i.Country,"State":i.State,"City":i.City,"Coupon":i.Coupon,"free":i.free,"SetbyMin":i.Store_id.SetbyMin,"MinimumOrderPrice":i.Store_id.MinimumOrderPrice,"DeliveryPrice":i.Store_id.DeliveryPrice}
                            a.append(response)
                        elif i.Brand_Id ==None:
                            response={"id":i.id,"username":i.created_by.username,"StoreName":i.Store_id.Store_Name,"ProductName":i.Product_id.Product_Name,"Image":image.image.url,
                                    "StoreDelivery":i.Store_id.Delivery,"StorePickup":i.Store_id.StoreFront,"StoreCurbsidePickup":i.Store_id.CurbSide_Pickup,"StoreAddress":i.Store_id.Store_Address,
                                    "StoreHours":i.Store_id.Hours,"StoreCurbSidePickupHours":i.Store_id.CurbSidePickupHours,"SubcategoryName":i.Sub_Category_id.name,"Cart_Quantity":i.Cart_Quantity,
                                    "Price":j,"TotalPrice":i.TotalPrice,"category":i.category,"created_by":i.created_by.id,"Product_id":i.Product_id.id,"Store_id":i.Store_id.id,"Image_id":i.Image_id.id,
                                    "Brand_Id":i.Brand_Id,"Sub_Category_id":i.Sub_Category_id.id,"Country":i.Country,"State":i.State,"City":i.City,"Coupon":i.Coupon,"free":i.free,"SetbyMin":i.Store_id.SetbyMin,"MinimumOrderPrice":i.Store_id.MinimumOrderPrice,"DeliveryPrice":i.Store_id.DeliveryPrice}
                            a.append(response)
                        elif i.Image_id == None:
                            response={"id":i.id,"username":i.created_by.username,"StoreName":i.Store_id.Store_Name,"ProductName":i.Product_id.Product_Name,"Image":image.image.url,
                                    "StoreDelivery":i.Store_id.Delivery,"StorePickup":i.Store_id.StoreFront,"StoreCurbsidePickup":i.Store_id.CurbSide_Pickup,"StoreAddress":i.Store_id.Store_Address,
                                    "StoreHours":i.Store_id.Hours,"StoreCurbSidePickupHours":i.Store_id.CurbSidePickupHours,"SubcategoryName":i.Sub_Category_id.name,"Cart_Quantity":i.Cart_Quantity,
                                    "Price":j,"TotalPrice":i.TotalPrice,"category":i.category,"created_by":i.created_by.id,"Product_id":i.Product_id.id,"Store_id":i.Store_id.id,"Image_id":i.Image_id,
                                    "Brand_Id":i.Brand_Id.id,"Sub_Category_id":i.Sub_Category_id.id,"Country":i.Country,"State":i.State,"City":i.City,"Coupon":i.Coupon,"free":i.free,"SetbyMin":i.Store_id.SetbyMin,"MinimumOrderPrice":i.Store_id.MinimumOrderPrice,"DeliveryPrice":i.Store_id.DeliveryPrice}
                            a.append(response)
                        elif i.Brand_Id ==None and i.Image_id == None:
                            response={"id":i.id,"username":i.created_by.username,"StoreName":i.Store_id.Store_Name,"ProductName":i.Product_id.Product_Name,"Image":image.image.url,
                                    "StoreDelivery":i.Store_id.Delivery,"StorePickup":i.Store_id.StoreFront,"StoreCurbsidePickup":i.Store_id.CurbSide_Pickup,"StoreAddress":i.Store_id.Store_Address,
                                    "StoreHours":i.Store_id.Hours,"StoreCurbSidePickupHours":i.Store_id.CurbSidePickupHours,"SubcategoryName":i.Sub_Category_id.name,"Cart_Quantity":i.Cart_Quantity,
                                    "Price":j,"TotalPrice":i.TotalPrice,"category":i.category,"created_by":i.created_by.id,"Product_id":i.Product_id.id,"Store_id":i.Store_id.id,"Image_id":i.Image_id,
                                    "Brand_Id":i.Brand_Id,"Sub_Category_id":i.Sub_Category_id.id,"Country":i.Country,"State":i.State,"City":i.City,"Coupon":i.Coupon,"free":i.free,"SetbyMin":i.Store_id.SetbyMin,"MinimumOrderPrice":i.Store_id.MinimumOrderPrice,"DeliveryPrice":i.Store_id.DeliveryPrice}
                            a.append(response)
                        else:
                            response={"id":i.id,"username":i.created_by.username,"StoreName":i.Store_id.Store_Name,"ProductName":i.Product_id.Product_Name,"Image":image.image.url,
                                    "StoreDelivery":i.Store_id.Delivery,"StorePickup":i.Store_id.StoreFront,"StoreCurbsidePickup":i.Store_id.CurbSide_Pickup,"StoreAddress":i.Store_id.Store_Address,
                                    "StoreHours":i.Store_id.Hours,"StoreCurbSidePickupHours":i.Store_id.CurbSidePickupHours,"SubcategoryName":i.Sub_Category_id.name,"Cart_Quantity":i.Cart_Quantity,
                                    "Price":j,"TotalPrice":i.TotalPrice,"category":i.category,"created_by":i.created_by.id,"Product_id":i.Product_id.id,"Store_id":i.Store_id.id,"Image_id":"",
                                    "Brand_Id":"","Sub_Category_id":i.Sub_Category_id.id,"Country":i.Country,"State":i.State,"City":i.City,"Coupon":i.Coupon,"free":i.free,"SetbyMin":i.Store_id.SetbyMin,"MinimumOrderPrice":i.Store_id.MinimumOrderPrice,"DeliveryPrice":i.Store_id.DeliveryPrice}
                            a.append(response)

            return Response(sorted(a,key=lambda x: x['id'],reverse=True))

        except Exception as e:
            return Response({'error' : str(e)},status=500)

# from rest_condition import Or
#from django.db.models import F




class AddAddtoCart(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            minimumorderquantity=0
            Store_id=request.data.get('Store_id')
            Product_id=request.data.get('Product_id')
            PriceId=request.data.get('PriceId')
            serializer = Serializer_AddtoCart(data=request.data, partial=True)
            if serializer.is_valid():
                User = AddtoCart.objects.filter(created_by=request.user)    
                if User:
                    for i in User:
                        if i.Store_id_id == Store_id:
                            s=User.filter(Product_id_id=Product_id)
                            if s:
                                d=s.filter(Price__id=PriceId)
                                if d:
                                    User = d.first()
                                    a=User.Cart_Quantity+request.data.get("Cart_Quantity")
                                    if User.Price["Quantity"]>= a:
                                        data = {"Cart_Quantity": a} 
                                        serialize=Serializer_AddtoCart(User,data=data,partial=True)
                                        if serialize.is_valid():
                                            serialize.save(update_fields=[{"Cart_Quantity": data}]) 
                                            if serialize.data["Coupon"]!="":
                                                coupon = Coupon.objects.filter(Store=serialize.data["Store_id"], CouponCode=serialize.data["Coupon"]).first()
                                                if coupon:
                                                    if coupon.DiscountType == 'PercentageDiscount':
                                                        if len(coupon.SpecificCustomer)!=0:
                                                            for i in coupon.SpecificCustomer:
                                                                if i !=request.user.id:
                                                                    return Response(f"This Coupon is Not Valid for {request.user.username}", status=status.HTTP_406_NOT_ACCEPTABLE)
                                                        carts = AddtoCart.objects.filter(created_by=request.user.id)
                                                        for i in carts:
                                                            if coupon.OrderCondition=="OrderQuantity":
                                                                for j in i.Product_id.copuon:
                                                                    if j["id"]==coupon.id:
                                                                        minimumorderquantity+=i.Cart_Quantity
                                                        cart_total = carts.aggregate(total=Sum('TotalPrice'))['total'] or 0
                                                        if coupon.MinimumOrderValue and cart_total < coupon.MinimumOrderValue:
                                                            return Response(f"Add upto {coupon.MinimumOrderValue} to apply this coupon", status=status.HTTP_406_NOT_ACCEPTABLE)
                                                        allproduct=[]
                                                        if coupon.AllProducts==True:
                                                            products=Product.objects.filter(Store_id_id=serialize.data["Store_id"])
                                                            for product in products:
                                                                for coup in product.copuon:
                                                                    if coup["id"]==coupon.id:
                                                                        allproduct.append(product.id)
                                                        All_Products = set(allproduct)
                                                        specific_products = set(coupon.SpecificProducts)
                                                        specific_categories = set(coupon.SpecificCategories)
                                                        for cart in carts:
                                                            product_id = cart.Product_id_id
                                                            category_id = cart.Product_id.Sub_Category_id.category_id_id
                                                            if product_id in specific_products or category_id in specific_categories or product_id in All_Products:
                                                                if coupon.OrderCondition=="OrderQuantity":
                                                                    if minimumorderquantity<coupon.MinimumOrderQuantity:
                                                                        cart.DiscountedAmount =0
                                                                        cart.Coupon=""
                                                                        cart.free=""
                                                                        cart.save()
                                                                        return Response("Minimum order quantity is not fulfill coupon requirement", status=status.HTTP_406_NOT_ACCEPTABLE)
                                                                if coupon.MaximumDiscount!=0:
                                                                    
                                                                    discount = min(cart.TotalPrice * coupon.PercentageAmount / 100, coupon.MaximumDiscount)
                                                                    cart.DiscountedAmount = cart.TotalPrice - discount
                                                                    cart.save()
                                                                else:
                                                                    discount = (cart.TotalPrice * coupon.PercentageAmount / 100)
                                                                    cart.DiscountedAmount = cart.TotalPrice - discount
                                                                    cart.save()
                                                            else:
                                                                cart.DiscountedAmount = 0
                                                                cart.Coupon=""
                                                                cart.free=""
                                                                cart.save()
                                                else:
                                                    carts = AddtoCart.objects.filter(created_by=request.user.id)
                                                    for i in carts:
                                                        i.DiscountedAmount=0
                                                        i.Coupon=""
                                                        i.free=""
                                                        i.save()
                                            else:
                                                carts = AddtoCart.objects.filter(created_by=request.user.id)
                                                for i in carts:
                                                    i.DiscountedAmount=0
                                                    i.Coupon=""
                                                    i.free=""
                                                    i.save()
                                            return Response({"status": "Update success", "data": serialize.data}, status=status.HTTP_200_OK)
                                        else:
                                            return Response({"error": serialize.errors},status=status.HTTP_400_BAD_REQUEST)
                                    else:
                                        return Response({"Out of Stock"},status=status.HTTP_406_NOT_ACCEPTABLE)
                                else:
                                    serializer.save(created_by=request.user)
                                    return Response({"status": "New Add to cart","data": serializer.data}, status=status.HTTP_200_OK)                  
                            else:
                                serializer.save(created_by=request.user)
                                return Response({"status": "success","data": serializer.data}, status=status.HTTP_200_OK)
                        else:
                            return Response('Empty Add to Cart',status=status.HTTP_201_CREATED) 
                else:
                    serializer.save(created_by=request.user)
                    return Response({"status": "New Add to Cart","data": serializer.data},status=status.HTTP_200_OK)
            else:
                return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)







    
#class UpdateAddtoCart(APIView):
#    permission_classes = [IsAuthenticated]

#    def post(self, request, id=None):
#        try:
#            User = AddtoCart.objects.get(id=id)
#            serializer = Serializer_AddtoCart(User, data=request.data, partial=True)
#            if serializer.is_valid():
#                serializer.save(modified_by=request.user.username)
#                return Response({"status": "success", "data": serializer.data}, status=status.HTTP_200_OK)
#            else:
#                return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
#            
#        except Exception as e:
#            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)






class UpdateAddtoCart(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id=None):
        try:
            minimumorderquantity=0
            User = AddtoCart.objects.get(id=id)
            serializer = Serializer_AddtoCart(User, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save(modified_by=request.user.username)
                if serializer.data["Coupon"]!="":
                    coupon = Coupon.objects.filter(Store=serializer.data["Store_id"], CouponCode=serializer.data["Coupon"]).first()
                    if coupon:
                        if coupon.DiscountType == 'PercentageDiscount':
                            if len(coupon.SpecificCustomer)!=0:
                                for i in coupon.SpecificCustomer:
                                    if i !=request.user.id:
                                        return Response(f"This Coupon is Not Valid for {request.user.username}", status=status.HTTP_406_NOT_ACCEPTABLE)
                            carts = AddtoCart.objects.filter(created_by=request.user.id)
                            for i in carts:
                                if coupon.OrderCondition=="OrderQuantity":
                                    for j in i.Product_id.copuon:
                                        if j["id"]==coupon.id:
                                            minimumorderquantity+=i.Cart_Quantity
                            cart_total = carts.aggregate(total=Sum('TotalPrice'))['total'] or 0
                            if coupon.MinimumOrderValue and cart_total < coupon.MinimumOrderValue:
                                return Response(f"Add upto {coupon.MinimumOrderValue} to apply this coupon", status=status.HTTP_406_NOT_ACCEPTABLE)
                            allproduct=[]
                            if coupon.AllProducts==True:
                                products=Product.objects.filter(Store_id_id=serializer.data["Store_id"])
                                for product in products:
                                    for coup in product.copuon:
                                        if coup["id"]==coupon.id:
                                            allproduct.append(product.id)
                            All_Products = set(allproduct)
                            specific_products = set(coupon.SpecificProducts)
                            specific_categories = set(coupon.SpecificCategories)
                            for cart in carts:
                                product_id = cart.Product_id_id
                                category_id = cart.Product_id.Sub_Category_id.category_id_id
                                if product_id in specific_products or category_id in specific_categories or product_id in All_Products:
                                    if coupon.OrderCondition=="OrderQuantity":
                                        if minimumorderquantity<coupon.MinimumOrderQuantity:
                                            cart.DiscountedAmount =0
                                            cart.Coupon=""
                                            cart.free=""
                                            cart.save()
                                            return Response("Minimum order quantity is not fulfill coupon requirement", status=status.HTTP_406_NOT_ACCEPTABLE)
                                    if coupon.MaximumDiscount!=0:
                                        discount = min(cart.TotalPrice * coupon.PercentageAmount / 100, coupon.MaximumDiscount)
                                        cart.DiscountedAmount = cart.TotalPrice - discount
                                        cart.save()
                                    else:
                                        discount = (cart.TotalPrice * coupon.PercentageAmount / 100)
                                        cart.DiscountedAmount = cart.TotalPrice - discount
                                        cart.save()
                                else:
                                    cart.DiscountedAmount = 0
                                    cart.Coupon=""
                                    cart.free=""
                                    cart.save()
                        elif coupon.DiscountType == 'BuyXgetYFree':
                            
                            if len(coupon.SpecificCustomer)!=0:
                                for i in coupon.SpecificCustomer:
                                    if i !=request.user.id:
                                        return Response(f"This Coupon is Not Valid for {request.user.username}", status=status.HTTP_406_NOT_ACCEPTABLE)
                            
                            carts = AddtoCart.objects.filter(created_by=request.user.id).order_by('TotalPrice')
                            cart_total = carts.aggregate(total=Sum('Cart_Quantity'))['total'] or 0
                            buyxgety=coupon.Buy+coupon.Get
                            if len(carts)>=buyxgety or cart_total>=buyxgety:
                                allproduct=[]
                                if coupon.AllProducts==True:
                                    products=Product.objects.filter(Store_id_id=serializer.data["Store_id"])
                                    for product in products:
                                        for coup in product.copuon:
                                            if coup["id"]==coupon.id:
                                                allproduct.append(product.id)
                                All_Products = set(allproduct)
                                specific_products = set(coupon.SpecificProducts)
                                specific_categories = set(coupon.SpecificCategories)
                                for cart in carts:
                                    product_id = cart.Product_id_id
                                    category_id = cart.Product_id.Sub_Category_id.category_id_id
                                    if product_id in specific_products or category_id in specific_categories or product_id in All_Products:
                                        sorted_a = sorted(carts, key=lambda x: x.Price["SalePrice"])
                                        for l in sorted_a:
                                            if l.Cart_Quantity>1:
                                                z=l.TotalPrice-l.Price["SalePrice"]
                                                l.DiscountedAmount=z
                                                l.free=str(coupon.Get)
                                                l.save()
                                                return Response("Coupon successfully used", status=status.HTTP_200_OK)
                                            else:
                                                z=l.Price["SalePrice"]
                                                l.DiscountedAmount=z
                                                l.free=str(coupon.Get)
                                                l.save()
                                                return Response("Coupon successfully used", status=status.HTTP_200_OK)
                        else:
                            return Response("Coupoun Not Found",status=status.HTTP_400_BAD_REQUEST)
                    else:
                        carts = AddtoCart.objects.filter(created_by=request.user.id)
                        for i in carts:
                            i.DiscountedAmount=0
                            i.Coupon=""
                            i.free=""
                            i.save()
                else:
                    carts = AddtoCart.objects.filter(created_by=request.user.id)
                    for i in carts:
                        i.DiscountedAmount=0
                        i.Coupon=""
                        i.free=""
                        i.save()                    

                return Response({"status": "success", "data": serializer.data}, status=status.HTTP_200_OK)
            else:
                return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class DeleteAddtoCart(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, id=None):
        try:
            User = get_object_or_404(AddtoCart, id=id)
            User.delete()
            return Response({"status": "success", "data": "Deleted"})
        except Exception as e:
            return Response({'error' : str(e)},status=500)    



    
    
    

    
    

class ClearAddtoCart(APIView):
    permission_classes=[IsAuthenticated]
    def post(self, request):
        try:
            AddtoCart.objects.filter(created_by=request.user).delete()
            serializer = Serializer_AddtoCart(data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save(created_by=request.user)
                return Response({"status": "success","data": serializer.data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class GetAddtoCartImage(APIView):
    def get(self,request,id=None):
        try:
            image=ProductImage.objects.filter(id=id)
            serialize=ProductImageSerializer(image,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=500)

class GetOrder(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        try:
            User = Order.objects.filter(created_by=request.user)
            serialize = Serializer_Order(User, many=True)
            
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=500)
    
    
from .ordercheck import sendmailoforderdetailsVendor,sendmailoforderdetailsCustomer
    
    
class AddOrder(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            w=[]
            d=[]
            f=[]
            q=[]
            Store=request.data.get('Store')
            
            serializer = Serializer_Order(data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save(created_by=request.user)
                a=Order.objects.filter(created_by=request.user).last()
                noti={"OrderStausUpdate":a.OrderId}
                notiserialize=Serializer_UserNotification(data=noti,partial=True)
                if notiserialize.is_valid():
                    notiserialize.save()
                AddtoCart.objects.filter(created_by=request.user).delete()
                User=Order.objects.filter(created_by=request.user).filter(Store=Store).first()
                Customer=User.created_by.email
                CustomerName=User.created_by.username
                vendoremail=User.Store.created_by.email
                storeaddress=User.Store.Store_Address
                s=a.Product
                icard=a.IdCard
                Store_Name=User.Store.Store_Name
                if len(s):
                    for i in s:
                        if i["Coupon"]!="":
                            coupon=Coupon.objects.filter(CouponCode=i["Coupon"],Store=Store).first()
                            if coupon:
                                if coupon.OnlyOnce==True:
                                    if request.user.id in coupon.OnlyOnceList:
                                        coupon.OnlyOnceList.remove(request.user.id)
                                        coupon.save()
                                elif coupon.Custom!=0:
                                    coupon.Custom=-1
                                    coupon.save()
                            else:
                                continue
                            
                        d.append(i["ProductName"])
                        e=i["StoreName"]
                        w.append(i["Price"]["Weight"])
                        f.append(i["Cart_Quantity"])
                        q.append(i["Price"]["SalePrice"])
                        zxc=Product.objects.filter(id=i["Product_id"]).first()
                        serialize=Serializer_Product(zxc).data
                        z=serialize["Prices"] 
                        for j in z:
                            for k in j["Price"]:
                                if k["id"]==i["Price"]["id"]:   
                                    k.update({ "Quantity" : k["Quantity"] - i["Cart_Quantity"]})
                                    if k["Quantity"]<1:
                                        k.update({ "Stock" : "Out of Stock"})
                                    weight=ProductWeight.objects.filter(product=i["Product_id"]).first()
                                    serializer1 = ProductWeightSerializer(weight, data=j, partial=True)
                                    if serializer1.is_valid():
                                        serializer1.save()
                sendmailoforderdetailsVendor(email_to=vendoremail,OrderId=a.OrderId,subtotal=a.subtotal,Address=a.Address,ProductName=d,Weight=w,Quantity=f,Price=q,storeaddress=storeaddress,IdCard=icard,CustomerName=CustomerName,Store_Name=Store_Name)
                sendmailoforderdetailsCustomer(email_to=Customer,OrderId=a.OrderId,subtotal=a.subtotal,Address=a.Address,ProductName=d,Weight=w,Quantity=f,Price=q,storeaddress=storeaddress,CustomerName=CustomerName)
                sendmailoforderdetailsAdmin(email_to="selnox88@gmail.com",OrderId=a.OrderId,subtotal=a.subtotal,Address=a.Address,ProductName=d,Weight=w,Quantity=f,Price=q,storeaddress=storeaddress,IdCard=z,CustomerName=CustomerName,Store_Name=Store_Name)
                sendmailoforderdetailsAdmin(email_to="sc1994308@gmail.com",OrderId=a.OrderId,subtotal=a.subtotal,Address=a.Address,ProductName=d,Weight=w,Quantity=f,Price=q,storeaddress=storeaddress,IdCard=z,CustomerName=CustomerName,Store_Name=Store_Name)
                return Response({"status": "success","data": serializer.data}, status=status.HTTP_201_CREATED)
            else:
                return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class UpdateOrder(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, id=None):
        try:
            
            User = Order.objects.get(OrderId=id)
            serializer = Serializer_Order(User, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save(modified_by=request.user.username)
                noti={"OrderStausUpdate":id}
                notiserialize=Serializer_UserNotification(data=noti,partial=True)
                if notiserialize.is_valid():
                    notiserialize.save()
                return Response({"status": "success", "data": serializer.data}, status=status.HTTP_200_OK)
            else:
                return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class DeleteOrder(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, id=None):
        try:
            User = get_object_or_404(Order, id=id)
            User.delete()
            return Response({"status": "success", "data": "Deleted"})
        except Exception as e:
            return Response({'error' : str(e)},status=500)

from django.db.models import Q
class GetDeliveryStores(APIView):
    def post(self, request):
        try:
            # Get location data and limit from request
            Country = request.data.get("Country", "").strip()
            State = request.data.get("State", "").strip()
            City = request.data.get("City", "").strip()
            limit = request.data.get("limit", 10000)

            # Initialize the base filter for store type and status
            base_filter = Q(Status="Active") & (
                Q(Store_Type__in=["delivery", "Curbside Pickup"]) |
                (Q(Store_Type="dispensary") & (Q(Delivery=True) | Q(CurbSide_Pickup=True)))
            )

            delivery_stores = Stores.objects.none()  # Default to an empty queryset

            # Step 1: If City is provided, filter by City, State, and Country
            if City:
                location_filter = Q(City=City) & Q(State=State) & Q(Country=Country)
                delivery_stores = Stores.objects.filter(location_filter & base_filter)[:limit]

            # Step 2: If no results or City is empty, filter by State and Country
            if not delivery_stores.exists() and State:
                location_filter = Q(State=State) & Q(Country=Country)
                delivery_stores = Stores.objects.filter(location_filter & base_filter)[:limit]

            # Step 3: If no results or State is empty, filter by Country only
            if not delivery_stores.exists() and Country:
                location_filter = Q(Country=Country)
                delivery_stores = Stores.objects.filter(location_filter & base_filter)[:limit]

            # Step 4: If no stores are found, return an appropriate message
            if not delivery_stores.exists():
                return Response({"message": "No delivery found in your area"}, status=status.HTTP_404_NOT_FOUND)

            # Serialize and return the filtered store data
            serialized_stores = Serializer_Store(delivery_stores, many=True).data

            # Prepare the response with categories and products for each store
            response_data = []
            for store in serialized_stores:
                store_id = store["id"]
                store_response = {
                    "Store_Name": store["Store_Name"],
                    "TotalRating": store["TotalRating"],
                    "rating": store["rating"],
                    "id": store_id,
                    "Store_Image": store["Store_Image"],
                    "Store_Address": store["Store_Address"],
                    "SetbyMin": store["SetbyMin"],
                    "DeliveryPrice": store["DeliveryPrice"],
                    "Store_Type": store["Store_Type"],
                    "Categories": []
                }

                # Fetch and categorize products for each store
                products = Product.objects.filter(Store_id=store_id)
                if products.exists():
                    category_map = {}
                    for product in products:
                        subcategory = SubCategory.objects.filter(id=product.Sub_Category_id_id).first()
                        if subcategory:
                            category = Category.objects.filter(id=subcategory.category_id_id).first()
                            if category:
                                category_name = category.name
                                if category_name not in category_map:
                                    category_map[category_name] = 0
                                category_map[category_name] += 1
                    
                    # Append categories to the response
                    for category_name, product_count in category_map.items():
                        store_response["Categories"].append({category_name: product_count})

                # Add a default category if no products exist
                if not store_response["Categories"]:
                    store_response["Categories"].append({"AllProduct": 0})

                response_data.append(store_response)

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetPickupStores(APIView):

    def get(self, request):
        try:
            Delivery = Stores.objects.filter(Order_Type="Pickup")
            DeliveryandPickup=Stores.objects.filter(Order_Type="Delivery and Pickup")
            User=Delivery or DeliveryandPickup
            serialize = Serializer_Store(User, many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)



 
class AllSubCategory(APIView):
    def get(self,request):
        try:
            category=Category.objects.all()
            serailize=Serializer_CategoryName(category,many=True)
            return Response(serailize.data,status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error' : str(e)},status=500)


#Brand
class GetBrand(APIView):

    def get(self, request, format=None):
        try:
            User = Brand.objects.all()
            serialize = Serializer_Brand(User, many=True)
            
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CategoryByStore(APIView):
    def post(self,request):
        try:
            s=[]
            z=[]
            Store_Id=request.data.get("Store_Id")
            product=Product.objects.filter(Store_id=Store_Id)
            for i in product:
                a=SubCategory.objects.filter(id=i.Sub_Category_id_id)
                for j in a:
                    b=Category.objects.filter(id=j.category_id_id)
                    serialize=Serializer_Category(b,many=True)
                    s.append(serialize.data)
            for l in s:
                if l not in z:
                    z.append(l)
            return Response(s,status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error' : str(e)},status=500)
class filterSubcategorybyStoreandCategory(APIView):
    def post(self,request):
        try:
            k=[]
            Store_Id=request.data.get("Store_Id")
            Category_Id=request.data.get("Category_Id")
            product=Product.objects.filter(Store_id=Store_Id)
            for i in product:
                a=SubCategory.objects.filter(id=i.Sub_Category_id_id)
                s=a.filter(category_id_id=Category_Id)
                for j in s:
                    response={"SubCategory_name":j.name,"id":j.id,"CatgoryId":j.category_id.id}
                    k.append(response)
            return Response(k,status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error' : str(e)},status=500)




class filterProductbyStoreandCategory(APIView):
    def post(self,request):
        try:
            Category_Id=request.data.get('Category_Id')
            Store_Id=request.data.get('Store_Id')
            user= Product.objects.filter(Sub_Category_id__category_id_id=Category_Id).filter(Store_id=Store_Id).filter(Status="Active")
            if user:
                serialize=Serializer_Product(user,many=True)
                return Response(serialize.data)
            else:
                return Response("There is no Product",status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class filterProductbyStoreandSubCategory(APIView):
    def post(self,request):
        try:
            Store_Id=request.data.get("Store_Id")
            SubCategory_Id=request.data.get("SubCategory_Id")
            product=Product.objects.filter(Store_id=Store_Id)
            a=product.filter(Sub_Category_id=SubCategory_Id)
            serialize=Serializer_Product(a,many=True)
            return Response(serialize.data,status=status.HTTP_200_OK)
                
        except Exception as e:  
            return Response({'error' : str(e)},status=500)
        







class HomePageFilter(APIView):
    def post(self,request):
        try:
            search=request.data.get("search", None)
            product=Product.objects.all()
            store=Stores.objects.all()
            brand=Brand.objects.all()
            category=Category.objects.all()
            subcategory=SubCategory.objects.all()
            if search:
                a=product.filter(Product_Name__icontains=search).filter(Status="Active").filter(deleted=False)
                s=store.filter(Store_Name__icontains=search).filter(Status="Active").filter(deleted=False)
                d=brand.filter(name__icontains=search).filter(Status="Active").filter(deleted=False)
                f=category.filter(name__icontains=search).filter(Status="Active").filter(deleted=False)
                g=subcategory.filter(name__icontains=search).filter(Status="Active").filter(deleted=False)
                if a or s or d or f or g:
                    if a:
                        serialize1=Serializer_Product(a,many=True).data
                        h={"Product":serialize1}
                    if s:
                        serialize2=Serializer_Store(s,many=True).data
                        h={"Store":serialize2}
                        if a:
                            h={"Product":serialize1,"Store":serialize2}
                    if d:
                        serialize3=Serializer_Brand(d,many=True).data
                        h={"Brand":serialize3}
                        if a:
                            h={"Product":serialize1,"Brand":serialize3}
                        if s:
                            h={"Store":serialize2,"Brand":serialize3}
                        if a and s:
                            h={"Product":serialize1,"Store":serialize2,"Brand":serialize3}
                    if f:
                        serialize4=Serializer_Category(f,many=True).data
                        h={"Category":serialize4}
                        if a:
                            h={"Product":serialize1,"Category":serialize4}
                        if s:
                            h={"Store":serialize2,"Category":serialize4}
                        if d:
                            h={"Brand":serialize3,"Category":serialize4}
                        if a and s:
                            h= {"Product":serialize1,"Store":serialize2,"Category":serialize4}
                        if a and s and d:
                            h= {"Product":serialize1,"Store":serialize2,"Brand":serialize3,"Category":serialize4}
                    if g:
                        serialize5=Serializer_SubCategory(g,many=True).data
                        h={"Sub_Category":serialize5}
                        if a:
                            h={"Product":serialize1,"Sub Category":serialize5}
                        if s:
                            h= {"Store":serialize2,"Sub Category":serialize5}
                        if d:
                            h ={"Brand":serialize3,"Sub Category":serialize5}
                        if f:
                            h={"Category":serialize4,"Sub Category":serialize5}
                        if a and s:
                            h= {"Product":serialize1,"Store":serialize2,"Sub Category":serialize5}
                        if a and s and d:
                            h= {"Product":serialize1,"Store":serialize2,"Brand":serialize3,"Sub Category":serialize5}
                        if a and s and d and f:
                            h= {"Product":serialize1,"Store":serialize2,"Brand":serialize3,"Category":serialize4,"Sub Category":serialize5}
                    return Response(h)
                else:
                    return Response("Not Found",status=status.HTTP_202_ACCEPTED)
            else:
                return Response("Blank",status=status.HTTP_202_ACCEPTED)
        except Exception as e:  
             return Response({'error' : str(e)},status=500)


from urllib.parse import unquote
import random            
class GoogleView(APIView):
    def post(self, request):
        a=random.randint(10, 99)
        payload = {'access_token': request.data.get("token")} 
        r = requests.get('https://www.googleapis.com/oauth2/v3/userinfo', params=payload)
        data = json.loads(r.text)

        if 'error' in data:
            content = {'message': 'wrong google token / this google token is already expired.'}
            return Response(content,status=status.HTTP_400_BAD_REQUEST)
        user = User.objects.filter(email=data['email']).filter(user_type='Customer').filter(status="Active").first()
        if not user:
            user = User()
            s = User.objects.filter(username=data['name'])
            if s:
                user.username = data['name']+str(a)
            else:
                user.username = data['name']
            user.password = make_password(BaseUserManager().make_random_password())
            user.email = data['email']
            user.googlelink=str(unquote(data['picture']))
            user.user_type="Customer"
            user.status="Active"
            user.save()

        token = RefreshToken.for_user(user)  
        response = {}
        response['username'] = user.username
        response['email']=user.email
        response['access_token'] = str(token.access_token)
        response['refresh_token'] = str(token)
        response['picture']=str(unquote(user.googlelink))
        return Response(response)


class AllHomePageBanner(APIView):
    def get(self,request):
        try:
            category=HomePageBanner.objects.filter(status="Active")
            serailize=Serializer_HomePageBanner(category,many=True)
            return Response(serailize.data,status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error' : str(e)},status=500)



class ResultHomeSearchFilter(APIView):
    def post(self,request):
        try:
            type=request.data.get('type')
            id=request.data.get('id')
            if type and id:
                if type == "Product":
                    product=Product.objects.filter(id=id)
                    serialize=Serializer_Product(product,many=True).data
                if type == "Store":
                    store=Stores.objects.filter(id=id)
                    serialize=Serializer_Store(store,many=True).data
                if type == "Brand":
                    brand=Brand.objects.filter(id=id)
                    serialize=Serializer_Brand(brand,many=True).data
                if type == "Category":
                    category=Category.objects.filter(id=id)
                    serialize=Serializer_Category(category,many=True).data
                if type == "Sub_Category":
                    subcategory=SubCategory.objects.filter(id=id)
                    serialize=Serializer_SubCategory(subcategory,many=True).data
                return Response({type:serialize})
            else:
                return Response({"Not Found"})
                    
        except Exception as e:
            return Response({'error':str(e)},status=500)


class GetBrandById(APIView):
    def get(self,request,id=None):
        try:
            product=Brand.objects.filter(id=id)
            serialize=Serializer_Brand(product,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetDispensary(APIView):
    def get(self,request,id=None):
        try:
            store=Stores.objects.filter(Store_Type='dispensary')
            serialize=Serializer_Store(store,many=True)
            return Response(serialize.data,status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetStoreById(APIView):
    def get(self,request,id=None):
        try:
            user=Stores.objects.filter(id=id)
            serialize=Serializer_Store(user,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=500)  


class GetReview(APIView):

    def get(self, request, id=None):
        try:
            User = Review.objects.filter(product=id)
            serialize = ReviewSerializer(User, many=True)
            
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=500)
    
    

class AddReview(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            product=request.data.get("product")
            User = Review.objects.filter(user=request.user.id)
            product=User.filter(product=product).first()
            if product and User:
                serializer = ReviewSerializer(product, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save(modified_by=request.user.username)
                    return Response({"status": "update", "data": serializer.data}, status.HTTP_200_OK)
                else:
                    return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
            else:
                serializer = ReviewSerializer(data=request.data,partial=True)
                if serializer.is_valid():
                    serializer.save(user=request.user)
                    return Response({"status": "success","data": serializer.data},status=status.HTTP_200_OK)
                else:
                    return Response({ "error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)             
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class UpdateReview(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id=None):
        try:
            

            User = Review.objects.get(id=id)
            serializer = ReviewSerializer(User, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save(modified_by=request.user.username)
                return Response({"status": "success", "data": serializer.data}, status.HTTP_200_OK)
            else:
                return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    

class DeleteReview(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, id=None):
        try:
            User = get_object_or_404(Review, id=id)
            User.delete()
            return Response({"status": "success", "data": "Deleted"})
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class GetComment(APIView):

    def get(self, request, id=None):
        try:

            User = BlogComment.objects.filter(Blog=id)
            CommentCount=BlogComment.objects.filter(Blog=id).count()
            serialize = CommentSerializer(User, many=True)
            response={"Comments":serialize.data,"CommentCounts":CommentCount}
            return Response(response)
        except Exception as e:
            return Response({'error' : str(e)},status=500)    
class AddComment(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            Blog=request.data.get("Blog")
            User = BlogComment.objects.filter(user=request.user)
            product=User.filter(Blog=Blog).first()
            if product and User:
                serializer = CommentSerializer(product, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    count=BlogComment.objects.filter(Blog=Blog).count()

                    return Response({"status": "update", "data": serializer.data,"CommentCounts":count}, status.HTTP_200_OK)
                else:
                    return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
            else:
                serializer = CommentSerializer(data=request.data,partial=True)
                if serializer.is_valid():
                    serializer.save(user=request.user)
                    count=BlogComment.objects.filter(Blog=Blog).count()

                    return Response({"status": "success","data": serializer.data,"CommentCounts":count},status=status.HTTP_200_OK)
                else:
                    return Response({ "error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)             
                   
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        

class UpdateComment(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id=None):
        try:
            

            User = BlogComment.objects.get(id=id)
            serializer = CommentSerializer(User, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save(modified_by=request.user.username)
                return Response({"status": "success", "data": serializer.data}, status.HTTP_200_OK)
            else:
                return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    

class DeleteComment(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, id=None):
        try:
            User = get_object_or_404(BlogComment, id=id)
            User.delete()
            return Response({"status": "success", "data": "Deleted"})
        except Exception as e:
            return Response({'error' : str(e)},status=500)


import os
FACEBOOK_DEBUG_TOKEN_URL = "https://graph.facebook.com/debug_token"
FACEBOOK_ACCESS_TOKEN_URL = "https://graph.facebook.com/v7.0/oauth/access_token"
FACEBOOK_URL = "https://graph.facebook.com/"                                                                            
class FacebookSignInView(APIView):
    def post(self, request):
        # get users access token from code in the facebook login dialog redirect
        # https://graph.facebook.com/v7.0/oauth/access_token?client_id={your-facebook-apps-id}&redirect_uri=http://localhost:8000/login/&client_secret={app_secret}&code={code-generated-from-login-result}
        user_access_token_payload = {
            "client_id": os.environ.get("FACEBOOK_APP_ID"),
            "redirect_uri": "https://sweede.net/login/",
            "client_secret": os.environ.get("FACEBOOK_APP_SECRET"),
            "code": request.query_params.get("code"),
        }
        user_access_token_request = requests.get(
            FACEBOOK_ACCESS_TOKEN_URL, params=user_access_token_payload
        )
        user_access_token_response = json.loads(user_access_token_request.text)
        if "error" in user_access_token_response:
            user_access_token_error = {
                "message": "wrong facebook access token / this facebook access token is already expired."
            }
            return Response(user_access_token_error)

        user_access_token = user_access_token_response["access_token"]

        # get developers access token
        # https://graph.facebook.com/v7.0/oauth/access_token?client_id={your-app-id}&client_secret={your-app-secret}&grant_type=client_credentials
        developers_access_token_payload = {
            "client_id": os.environ.get("FACEBOOK_APP_ID"),
            "client_secret": os.environ.get("FACEBOOK_APP_SECRET"),
            "grant_type": "client_credentials",
        }
        developers_access_token_request = requests.get(
            FACEBOOK_ACCESS_TOKEN_URL, params=developers_access_token_payload
        )
        developers_access_token_response = json.loads(
            developers_access_token_request.text
        )

        if "error" in developers_access_token_response:
            developers_access_token_error = {
                "message": "Invalid request for access token."
            }
            return Response(developers_access_token_error)

        developers_access_token = developers_access_token_response["access_token"]
        # inspect the users access token --> validate to make sure its still valid
        # https://graph.facebook.com/debug_token?input_token={token-to-inspect}&access_token={app-token-or-admin-token}

        verify_user_access_token_payload = {
            "input_token": user_access_token,
            "access_token": developers_access_token,
        }

        verify_user_access_token_request = requests.get(
            FACEBOOK_DEBUG_TOKEN_URL, params=verify_user_access_token_payload
        )
        verify_user_access_token_response = json.loads(
            verify_user_access_token_request.text
        )

        if "error" in verify_user_access_token_response:
            verify_user_access_token_error = {
                "message": "Could not verifying user access token."
            }
            return Response(verify_user_access_token_error)

        user_id = verify_user_access_token_response["data"]["user_id"]

        # get users email
        # https://graph.facebook.com/{your-user-id}?fields=id,name,email&access_token={your-user-access-token}
        user_info_url = FACEBOOK_URL + user_id
        user_info_payload = {
            "fields": "id,name,email",
            "access_token": user_access_token,
        }

        user_info_request = requests.get(user_info_url, params=user_info_payload)
        user_info_response = json.loads(user_info_request.text)

        users_email = user_info_response["email"]

        # create user if not exist
        try:
            user = User.objects.get(email=user_info_response["email"])
        except User.DoesNotExist:
            user = User()
            user.username = user_info_response["email"]
            # provider random default password
            user.password = make_password(BaseUserManager().make_random_password())
            user.email = user_info_response["email"]
            user.save()

        token = RefreshToken.for_user(
            user
        )  # generate token without username & password
        response = {}
        response["username"] = user.username
        response["access_token"] = str(token.access_token)
        response["refresh_token"] = str(token)
        return Response(response)


class DeliveryAddress(APIView):
    def post(self, request,id=None):
        try:
            delivery=request.data.get('delivery')
            s=Stores.objects.filter(id=id).first()
            for i in s.Locations:
                a=i["Zip"]
                if delivery==a:
                    return Response("Matched")
            else:
                return Response("Not Matched")
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class GetPromotionalBanners(APIView):
    def get(self, request, format=None):
        try:
            User =PromotionalBanners.objects.filter(status="Active")
            serialize = Serializer_PromotionalBanners(User, many=True)
            
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class GetDeliveryCheck(APIView):
    def post(self, request, format=None):
        try:
            PinCode=request.data.get('PinCode')
            Store=request.data.get('Store')
            User =Stores.objects.filter(id=Store).filter(Locations__icontains=PinCode)
            if User:
                return Response("Success")
            else:
                return Response("Not Found")
        except Exception as e:
            return Response({'error' : str(e)},status=500)

class CountProductAccordingToCategory(APIView):
    def get(self, request, id=None):
        try:
            s=[]
            product =Product.objects.filter(Store_id=id)
            for i in product:
                a=SubCategory.objects.filter(id=i.Sub_Category_id_id)
                for j in a:
                    b=Category.objects.filter(id=j.category_id_id)
                    for k in b:
                        response={"Category":k.name,"Count":b.count()}
                        s.append(response)
            return Response(s)
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class GetNewsById(APIView):
    def get(self, request, id=None):
        try:
            User = News.objects.filter(id=id)
            serialize = Serializer_News(User, many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UpdateUserProfile(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            a=request.user.id
            user = User.objects.get(id=a)
            serializer = UserProfileSerializer(user, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save(modified_by=request.user.username)
                return Response({"status": "success", "data": serializer.data}, status.HTTP_200_OK)
            else:
                return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    
class GetUserProfile(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        try:
            a=request.user.id
            user = User.objects.get(id=a)
            serializer = UserProfileSerializer(user)
            return Response( serializer.data, status.HTTP_200_OK)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class YouMayAlsoLike(APIView):
    def post(self,request):
        try:
            category=request.data.get('category')
            store_id=request.data.get('store_id')
            user= Product.objects.filter(Sub_Category_id__category_id=int(category)).filter(Store_id=int(store_id)).filter(Status="Active")
            if user:
                serialize=Serializer_Product(user,many=True)
                return Response(serialize.data)
            else:
                return Response("There is no Product",status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetWishList(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        try:
            q=[]
            User = Wishlist.objects.filter(created_by=request.user)
            for i in User:
                a=Product.objects.filter(id=i.product.id)       
                serialize = Serializer_Product(a, many=True).data
                for j in serialize:
                    q.append(j)
            return Response(q)
        except Exception as e:
            return Response({'error' : str(e)},status=500)      

class AddWishList(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            product=request.data.get("product")
            a=Wishlist.objects.filter(created_by=request.user)
            s=a.filter(product=product).first()
            if s:
                User = get_object_or_404(Wishlist, id=s.id)
                User.delete()
                return Response({"status": "success", "data": "Remove From WishList"})
            else:
                serializer = Serializer_Wishlist(data=request.data,partial=True)
                if serializer.is_valid():
                    serializer.save(created_by=request.user)
                    return Response({"status": "success","data": serializer.data},status=status.HTTP_200_OK)
                else:
                    return Response({ "error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class UpdateWishList(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id=None):
        try:
            

            User = Wishlist.objects.get(id=id)
            serializer = Serializer_Wishlist(User, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save(modified_by=request.user.username)
                return Response({"status": "success", "data": serializer.data}, status.HTTP_200_OK)
            else:
                return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    

class DeleteWishList(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, id=None):
        try:
            User = get_object_or_404(Wishlist, id=id)
            User.delete()
            return Response({"status": "success", "data": "Deleted"})
        except Exception as e:
            return Response({'error' : str(e)},status=500)



class GetDeliveryStoresHomepage(APIView):
    def post(self, request):
        try:
            Country = request.data.get("Country", "").strip()
            State = request.data.get("State", "").strip()
            City = request.data.get("City", "").strip()
            limit =  request.data.get("limit",10 )

            # Initialize the base filter for store type and status
            base_filter = Q(Status="Active") & (
                Q(Store_Type__in=["delivery", "Curbside Pickup"]) |
                (Q(Store_Type="dispensary") & (Q(Delivery=True) | Q(CurbSide_Pickup=True)))
            )
            
            
            delivery_stores = Stores.objects.none()  # Default to an empty queryset

            # Step 1: If City is provided and not empty, try filtering by City, State, and Country
            if City:
                location_filter = Q(City=City) & Q(State=State) & Q(Country=Country)
                delivery_stores = Stores.objects.filter(location_filter & base_filter)[:limit]

            # Step 2: If City is empty or no results, try filtering by State and Country
            if not delivery_stores.exists() and State:
                location_filter = Q(State=State) & Q(Country=Country)
                delivery_stores = Stores.objects.filter(location_filter & base_filter)[:limit]

            # Step 3: If State is empty or no results, try filtering by Country only
            if not delivery_stores.exists() and Country:
                location_filter = Q(Country=Country)
                delivery_stores = Stores.objects.filter(location_filter & base_filter)[:limit]

            # Step 4: If no results are found, return "No Delivery in your Area"
            if not delivery_stores.exists():
                return Response("No Delivery in your Area", status=status.HTTP_400_BAD_REQUEST)

            # If stores are found, serialize and return the data
            serialize = Serializer_Store(delivery_stores, many=True)
            return Response(serialize.data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


          
class GetPendingOrder(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        try:
            User = Order.objects.filter(created_by=request.user)
            pending=User.filter(Order_Status="Pending")
            serialize = Serializer_Order(pending, many=True)
            
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=500)
        
class GetDeliveredOrder(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        try:
            User = Order.objects.filter(created_by=request.user)
            Delivered=User.filter(Order_Status="Delivered")
            serialize = Serializer_Order(Delivered, many=True)
            
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=500)
        
class GetCancelOrder(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        try:
            User = Order.objects.filter(created_by=request.user)
            Cancel=User.filter(Order_Status="Cancel")
            serialize = Serializer_Order(Cancel, many=True)
            
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=500)
        
class GetProcessingOrder(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        try:
            User = Order.objects.filter(created_by=request.user)
            Processing=User.filter(Order_Status="Processing")
            serialize = Serializer_Order(Processing, many=True)
            
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class GetOrderBYID(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request,id=None):
        try:
            User = Order.objects.filter(OrderId=id)
            serialize = Serializer_Order(User, many=True)
            
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=500)

class GetDispensary_Product(APIView):
    def get(self,request,format=None):
        try:
            user = Stores.objects.filter(Store_Type="dispensary")
            active=user.filter(Status="Active")
            if active:
                for i in active:
                    product=Product.objects.filter(Store_id=i.id)
                    serialize=Serializer_Product(product,many=True)
                return Response(serialize.data,status=status.HTTP_200_OK)
            else:
                return Response("No Available Dispensaries",status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class getReviewbyId(APIView):
    permission_classes = [IsAuthenticated]
    def get(self,request,id=None,productId=None):
        try:
            user = Review.objects.filter(user=id)
            product=user.filter(product=productId)
            serialize=ReviewSerializer(product,many=True)
            return Response(serialize.data,status=status.HTTP_200_OK)
           
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class AverageReviewAndRating(APIView):
    def get(self,request,id=None):
        try:
            user = Review.objects.filter(product=id)
            totalUser=user.count()
            if user :
                onestarCount=user.filter(rating=1).count()
                twostarCount=user.filter(rating=2).count()
                threestarCount=user.filter(rating=3).count()
                fourstarCount=user.filter(rating=4).count()
                fivestarCount=user.filter(rating=5).count()
                sum=(onestarCount+twostarCount+threestarCount+fourstarCount+fivestarCount)            
                OneStar=((onestarCount)/sum)*100
                TwoStar=((twostarCount)/sum)*100
                ThreeStar=((threestarCount)/sum)*100
                FourStar=((fourstarCount)/sum)*100
                FiveStar=((fivestarCount)/sum)*100
                
                AverageReview=(1*OneStar+2*TwoStar+3*ThreeStar+4*FourStar+5*FiveStar)/(OneStar+TwoStar+ThreeStar+FourStar+FiveStar)
                product=Product.objects.filter(id=id).first()
                serialize=Serializer_Product1(product,data=request.data,partial=True)
                if serialize.is_valid():
                    serialize.save(rating=AverageReview,TotalRating=totalUser)
                    return Response({"OneStar":round(OneStar,0),"TwoStar":round(TwoStar,0),"ThreeStar":round(ThreeStar,0),"FourStar":round(FourStar,0),"FiveStar":round(FiveStar,0),"AverageReview":round(AverageReview,2),"TotalReview":totalUser})
            else:
                return Response({"OneStar":0,"TwoStar":0,"ThreeStar":0,"FourStar":0,"FiveStar":0,"AverageReview":0,"TotalReview":0})
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class AllUser(APIView):
    def get(self,request):
        try:
            a=[]
            user=User.objects.all()
            for i in user:
                response=i.id
                a.append(response)
            return Response(a)
                  
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class GetBlankImage(APIView):

    def get(self, request, format=None):
        try:

            User = BlankImage.objects.select_related().all()
            serialize = Serializer_BlankImage(User, many=True)
            return Response(serialize.data)

        except Exception as e:
            return Response({'error' : str(e)},status=500)
    
    
    
    
class AddBlankImage(APIView):

    def post(self, request):
        try:

            serializer = Serializer_BlankImage(data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({"status": "success","data": serializer.data}, status.HTTP_200_OK)
            else:
                return Response({ "error":serializer.errors},status=status.HTTP_400_BAD_REQUEST)


        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

class UpdateBlankImage(APIView):

    def post(self, request, id=None):
        try:

            User = BlankImage.objects.get(id=id)
            serializer = Serializer_BlankImage(User, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({"status": "success", "data": serializer.data}, status.HTTP_200_OK)
            else:
                return Response({ "error":serializer.errors},status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        


class DeleteBlankImage(APIView):

    def delete(self, request, id=None):
        try:

            User = get_object_or_404(BlankImage, id=id)
            User.delete()
            return Response({"status": "success", "data": "Deleted"})

        except Exception as e:
            return Response({'error' : str(e)},status=500)


class GetBlogLike(APIView): 

    def get(self, request, id=None):
        try:

            User = BlogLike.objects.filter(Blog=id)
            LikeCount=BlogLike.objects.filter(Blog=id).filter(like=True).count()
            serialize = LikeSerializer(User, many=True)
            response={"Like":serialize.data,"LikeCount":LikeCount}
            return Response(response)

        except Exception as e:
            return Response({'error' : str(e)},status=500)
        
    
    
    
class AddBlogLike(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        try:
            Blog=request.data.get("Blog")
            User = BlogLike.objects.filter(user=request.user).filter(Blog=Blog).first()
            if User:
                serializer = LikeSerializer(User, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    return Response({"status": "success", "data": serializer.data}, status.HTTP_200_OK)
            else:

                serializer = LikeSerializer(data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save(user=request.user)
                    return Response({"status": "success","data": serializer.data}, status.HTTP_200_OK)
                else:
                    return Response({ "error":serializer.errors},status=status.HTTP_400_BAD_REQUEST)


        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AddBlogView(APIView):
    def post(self, request):
        try: 
            blog=request.data.get("blog")
            count=BlogView.objects.filter(blog=int(blog)).count()
            view=BlogView.objects.filter(blog=int(blog)).first()
            if view.ViewCount==0:
                serialize=Serializer_BlogView(data=request.data,partial=True)
                if serialize.is_valid():
                    serialize.save(ViewCount=view.ViewCount+1)
                    response={"data":serialize.data,"ViewCount":count}
                    
                    return Response(response)
            else:
                serialize=Serializer_BlogView( data=request.data,partial=True)
                if serialize.is_valid():
                    serialize.save(ViewCount=view.ViewCount+1)
                    response={"data":serialize.data,"ViewCount":count}              
                
                return Response(response)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

class FilterDispensaries(APIView):
    def post(self,request):
        try:
            store=request.data.get("store")
            Country=request.data.get("Country")
            State=request.data.get("State")
            City=request.data.get("City")
            if City or State or Country:
                check=Stores.objects.filter(Store_Name__icontains=store).filter(Store_Type="dispensary").filter(City=City)
                serialize=Serializer_Store(check,many=True)
                if len(check)==0:
                    check1=Stores.objects.filter(Store_Name__icontains=store).filter(Store_Type="dispensary").filter(State=State)
                    serialize1=Serializer_Store(check1,many=True)

                    if len(check1)==0:
                        check2=Stores.objects.filter(Store_Name__icontains=store).filter(Store_Type="dispensary").filter(Country=Country)
                        serialize2=Serializer_Store(check2,many=True)
                        return Response(serialize2.data)
                    return Response(serialize1.data)
                return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class HighPriceToLowPrice(APIView):
    def get(self,request,id=None):
        try:
            a=[]
            z=[]
            q=[]
            product=Product.objects.filter(Store_id=id)
            serialize=Serializer_Product(product,many=True).data
            for i in serialize:
                for j in  i["Prices"]:
                    for k in j["Price"]:
                        response={"Price":k,"Product":i["id"]}
                        a.append(response)
                        
            lines = sorted(a, key=lambda k: k['Price'].get('SalePrice', 0), reverse=True)
            for m in lines:
                product=Product.objects.filter(id=m["Product"])
                serialize=Serializer_Product(product,many=True).data
                z.append(serialize)
            for x in z:
                if x not in q:
                    q.append(x)
            return Response(q)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class GetAllProduct(APIView):
    def post(self, request, format=None):
        try:
            Country = request.data.get("Country")
            State = request.data.get("State")
            City = request.data.get("City")
            limit = request.data.get("limit", Product.objects.filter(Status="Active").count())
            base_filter = Q(Status="Active") & Q(deleted=False)
             # This will hold the filtered store results
            Productlist = Product.objects.none()
            # Step 1: Filter by City, State, and Country if City is provided
            if City:
                location_filter = Q(Store_id__City=City) & Q(Store_id__State=State) & Q(Store_id__Country=Country)
                Productlist = Product.objects.filter(location_filter & base_filter).order_by('-created_by')[:limit]

            # Step 2: If City is empty or no results, try filtering by State and Country
            if not Productlist.exists() and State:
                location_filter = Q(Store_id__State=State) & Q(Store_id__Country=Country)
                Productlist = Product.objects.filter(location_filter & base_filter).order_by('-created_by')[:limit]

            # Step 3: If State is empty or no results, try filtering by Country only
            if not Productlist.exists() and Country:
                location_filter = Q(Store_id__Country=Country)
                Productlist = Product.objects.filter(location_filter & base_filter).order_by('-created_by')[:limit]

            # Step 4: If no results are found, return "No Delivery in your Area"
            if not Productlist.exists():
                return Response("No Product Found")

            # If products are found, serialize and return the data
            serialize = Serializer_Product(Productlist, many=True)
            return Response(serialize.data, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetStoreReview(APIView):
    def get(self,request,id=None):
        try:
            like=StoreReview.objects.filter(Store=id)
            serialize=StoreReviewSerializer(like,many=True).data
            return Response(serialize)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AddStoreReview(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            Store=request.data.get("Store")
            User = StoreReview.objects.filter(user=request.user.id)
            product=User.filter(Store=Store).first()
            if product and User:
                serializer = StoreReviewSerializer(product, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save(modified_by=request.user.username)
                    return Response({"status": "update", "data": serializer.data}, status.HTTP_200_OK)
                else:
                    return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
            else:
                serializer = StoreReviewSerializer(data=request.data,partial=True)
                if serializer.is_valid():
                    serializer.save(user=request.user)
                    return Response({"status": "success","data": serializer.data},status=status.HTTP_200_OK)
                else:
                    return Response({ "error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)             
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class UpdateStoreReview(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id=None):
        try:
            

            User = StoreReview.objects.get(id=id)
            serializer = StoreReviewSerializer(User, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save(modified_by=request.user.username)
                return Response({"status": "success", "data": serializer.data}, status.HTTP_200_OK)
            else:
                return Response({"error": serializer.errors},status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    

class DeleteStoreReview(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, id=None):
        try:
            User = get_object_or_404(StoreReview, id=id)
            User.delete()
            return Response({"status": "success", "data": "Deleted"})
        except Exception as e:
            return Response({'error' : str(e)},status=500)
        
        
        
class getStoreReviewbyId(APIView):
    permission_classes = [IsAuthenticated]
    def get(self,request,id=None,Store=None):
        try:
            user = StoreReview.objects.filter(user=id)
            product=user.filter(Store=Store)
            serialize=StoreReviewSerializer(product,many=True)
            return Response(serialize.data,status=status.HTTP_200_OK)
           
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class AverageStoreReviewAndRating(APIView):
    def get(self,request,id=None):
        try:
            user = StoreReview.objects.filter(Store=id)
            totalUser=user.count()
            if user :
                onestarCount=user.filter(rating=1).count()
                twostarCount=user.filter(rating=2).count()
                threestarCount=user.filter(rating=3).count()
                fourstarCount=user.filter(rating=4).count()
                fivestarCount=user.filter(rating=5).count()
                sum=(onestarCount+twostarCount+threestarCount+fourstarCount+fivestarCount)            
                OneStar=((onestarCount)/sum)*100
                TwoStar=((twostarCount)/sum)*100
                ThreeStar=((threestarCount)/sum)*100
                FourStar=((fourstarCount)/sum)*100
                FiveStar=((fivestarCount)/sum)*100
                AverageReview=(1*OneStar+2*TwoStar+3*ThreeStar+4*FourStar+5*FiveStar)/(OneStar+TwoStar+ThreeStar+FourStar+FiveStar)
                product=Stores.objects.filter(id=id).first()
                serialize=Serializer_Store(product,data=request.data,partial=True)
                if serialize.is_valid():
                    serialize.save(rating=AverageReview,TotalRating=totalUser)
                    return Response({"OneStar":round(OneStar,0),"TwoStar":round(TwoStar,0),"ThreeStar":round(ThreeStar,0),"FourStar":round(FourStar,0),"FiveStar":round(FiveStar,0),"AverageReview":round(AverageReview,2),"TotalReview":totalUser})
            else:
                return Response({"OneStar":0,"TwoStar":0,"ThreeStar":0,"FourStar":0,"FiveStar":0,"AverageReview":0,"TotalReview":0      })
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class AddSubscribe(APIView):
    def post(self,request):
        try:
            serialize=Serializer_Subscribe(data=request.data,partial=True)
            if serialize.is_valid():
                serialize.save()
                return Response({"status": "success","data": serialize.data}, status.HTTP_200_OK)
            else:
                return Response({ "error":serialize.errors},status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UpdateViewCount(APIView):
    def post(self,request):
        try:
            id=request.data.get("id")
            news=News.objects.filter(id=id).first()
            serializer = Serializer_News(news, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save(modified_by=request.user.username)
                return Response({"status": "success", "data": serializer.data},status=200)

            else:
                return Response({"status": "error", "data": serializer.errors},status=400)

        except Exception as e:
            return Response({'error' : str(e)},status=500)




class ProductByCategorybyStore(APIView):
    def get(self,request,id=None):
        try:
            store_id=request.GET.get('store_id')
            user= Product.objects.filter(Sub_Category_id__category_id=id).filter(Store_id=store_id).filter(Status="Active")
            # active=Product.objects.filter(Status="Active")
            if user:
                serialize=Serializer_Product(user,many=True)
                return Response(serialize.data)
            else:
                return Response("There is no Product",status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class AddUserProfileOrderDetails(APIView):
    permission_classes = [IsAuthenticated]
    def post(self,request):
        try:
            User = UserProfileOrderDetails.objects.filter(user=request.user).first()
            if User:
                serializer = Serializer_UserProfileOrderDetails(User, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save(modified_by=request.user)
                    return Response({"status": "success", "data": serializer.data}, status.HTTP_200_OK)
            else:
                serializer = Serializer_UserProfileOrderDetails(data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save(user=request.user)
                    return Response({"status": "success","data": serializer.data}, status.HTTP_200_OK)
                else:
                    return Response({ "error":serializer.errors},status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        
class GetUserProfileOrderDetails(APIView):
    permission_classes = [IsAuthenticated]
    def get(self,request):
        try:
            view=UserProfileOrderDetails.objects.filter(user=request.user.id)
            serialize=Serializer_UserProfileOrderDetails(view,many=True)
            return Response(serialize.data, status.HTTP_200_OK)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class BuyXGetYDiscount(APIView):
    def get(self,request):
        try:
            z=[]
            discount=Coupon.objects.filter(DiscountType='Buy X get Y')
            for i in discount:
                a=i.CustomerBuys
                if a:
                    for j in a:
                        for k in j["Product"]:
                            l=Product.objects.filter(id=k)
                            serialize=Serializer_Product(l,many=True).data
                            for m in serialize:
                                z.append(m)
            return Response(z, status.HTTP_200_OK)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

from operator import itemgetter

class PopularStrain(APIView):
    def get(self, request):
        try:
            x=[]
            User = Order.objects.all()
            top=User.filter(Order_Status="Delivered")
            for i in top:
                for j in i.Product:
                    productCount=Order.objects.filter(Product__icontains=j["Product_id"]).count()
                    product=Product.objects.filter(id=j["Product_id"])
                    serialize=Serializer_Product(product,many=True)
                    x.append({"Product":serialize.data,"ProductSalesCount":productCount})
            x.sort(key = itemgetter('ProductSalesCount'), reverse=True)
            return Response(x)
        except Exception as e:
            return Response({'error' : str(e)},status=500)

class PriceFilter(APIView):
    def post(self,request):
        try:
            a=[]
            z=[]
            p=[]
            Store=request.data.get("Store")
            MinPrice=request.data.get("MinPrice")
            MaxPrice=request.data.get("MaxPrice")
            product=Product.objects.filter(Store_id=Store)
            serialize=Serializer_Product(product,many=True).data
            for i in serialize:
                for j in i["Prices"]:
                    for k in j["Price"]:
                        if MinPrice <= k["SalePrice"] <= MaxPrice:
                            response={"Product":i["id"],"Price":k["SalePrice"]}
                            a.append(response)
            for l in a:
                product=Product.objects.filter(id=l["Product"])
                serialize=Serializer_Product(product,many=True).data
                for m in serialize:
                    z.append(m)
            for t in z:
                    if t not in p:
                        p.append(t)
            return Response(p)
            
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

       
class GetSiteMap(APIView):
    def get(self, request):
        try:
            User = SiteMap.objects.all()
            serialize = Serializer_SiteMap(User, many=True)
            return Response(serialize.data,status=200)
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class AddSiteMap(APIView):
    def post(self, request):
        try:
            serializer = Serializer_SiteMap(data=request.data, partial=True)
            if serializer.is_valid(): 
                serializer.save()
                return Response({"status": "success","data": serializer.data}, status.HTTP_200_OK)
            else:
                return Response({ "error":serializer.errors},status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class UpdateSiteMap(APIView):
    def post(self, request, id=None):
        serializer = None  # Initialize serializer to None
        try:
            j = request.data.get("j")
            a = request.data.get("formate") 
            if j is not None:
                user = SiteMap.objects.filter(id=id).first()
                if user is None:
                    return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

                if j + a not in user.Xml or j not in user.Xml:
                    if j in user.Xml:
                        user.Xml.remove(j)
                        user.Xml.append(j + a)
                    else:
                        if j + a not in user.Xml:
                            user.Xml.append(j + a)

                    asd = {"Xml": user.Xml}
                    serializer = Serializer_SiteMap(user, data=asd, partial=True)
                    
                    if serializer.is_valid():
                        serializer.save(modified_by=request.user.username)
                        return Response({"status": "success", "data": serializer.data}, status=status.HTTP_200_OK)
                    else:
                        return Response({"error": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

                return Response({"status": "success", "data": serializer.data}, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class UpdateSiteMapManual(APIView):
    def post(self, request, id=None):
        try:
            j=request.data.get("j")
            if j!=None:
                User = SiteMap.objects.filter(id=id).first()
                if j not in User.Xml:
                            User.Xml.append(j)
                asd={"Xml":User.Xml}
                serializer = Serializer_SiteMap(User,data=asd, partial=True)    
                if serializer.is_valid():
                    serializer.save(modified_by=request.user.username)
                    return Response({"status": "success", "data": serializer.data}, status.HTTP_200_OK)
                else:
                    return Response({ "error":serializer.errors},status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response("")
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class DeleteSiteMap(APIView):
    def delete(self, request, id=None):
        try:
            User = get_object_or_404(SiteMap, id=id)
            User.delete()
            return Response({"status": "success", "data": "Deleted"})
        except Exception as e:
            return Response({'error' : str(e)},status=500)
        

class getSitemapbyId(APIView):
    def get(self,request,id=None):
        try:
            site=SiteMap.objects.filter(id=id)
            serialize=Serializer_SiteMap(site,many=True)
            return Response(serialize.data,status=200)
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class GetProductByStoreAndBrand(APIView):
    def get(self,request,store=None,brand=None):
        try:
            product=Product.objects.filter(Store_id=store).filter(Brand_id=brand)
            serialize=Serializer_Product(product,many=True)
            return Response(serialize.data,status=200)
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class GetBrandByStore(APIView):
    def get(self,request,id=None):
        try:
            z=[]
            brand=Product.objects.filter(Store_id=id)
            for i in brand:
                a=Product.objects.filter(Brand_id=i.Brand_id)
                for j in a:
                    response={"BrandName":j.Brand_id.name}
                    z.append(response)
            return Response(z,status=200)
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class GetBrandByStore(APIView):
    def get(self,request,id=None):
        try:
            z=[]
            x=[]
            brand=Product.objects.filter(Store_id=id)
            for i in brand:
                a=brand.filter(Brand_id=i.Brand_id)
                if a:
                    for j in a:
                        if j.Brand_id == None:
                            x.append({"None":None})
                        else:
                            response={"name":j.Brand_id.name,"id":j.Brand_id_id,"Store_id":j.Store_id_id}
                            z.append(response)
                    return Response(z,status=200)
                else:
                    return Response("No Brand in this Store")
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class ProductFilterByWeightandStore(APIView):
    def post(self,request):
        try:
            a=[]
            z=[]
            store=request.data.get("store")
            weight=request.data.get("weight")
            product=Product.objects.filter(Store_id=store)
            serialize=Serializer_Product(product,many=True).data
            for i in serialize:
                for j in i["Prices"]:
                    for k in j["Price"]:
                        if k["Weight"]==weight:
                            response={"Product":i["id"],"Price":k["Weight"]}
                            a.append(response)
                        else:
                            continue
            for l in a:
                product=Product.objects.filter(id=l["Product"])
                serialize=Serializer_Product(product,many=True).data
                for m in serialize:
                    z.append(m)
            return Response(z,status=200)
        except Exception as e:
            return Response({'error' : str(e)},status=500)

class ProductFilterByUnitandStore(APIView):
    def post(self,request):
        try:
            a=[]
            z=[]
            Store=request.data.get("Store")
            MinUnit=request.data.get("MinUnit")
            MaxUnit=request.data.get("MaxUnit")
            product=Product.objects.filter(Store_id=Store)
            serialize=Serializer_Product(product,many=True).data
            for i in serialize:
                for j in i["Prices"]:
                    for k in j["Price"]:
                        if k["Unit"]=='' or k["Unit"]==None:
                            continue
                        else:
                            if (MinUnit) <= int(k["Unit"]) <= (MaxUnit):
                                response={"Product":i["id"],"Unit":k["Unit"]}
                                a.append(response)
                            else:
                                continue
            for l in a:
                product=Product.objects.filter(id=l["Product"])
                serialize=Serializer_Product(product,many=True).data
                for m in serialize:
                    z.append(m)
            return Response(z)
            
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class BlogSearchApi(APIView):
    def post(self, request):
        try:
            search=request.data.get('search')
            blog=News.objects.filter(Title__icontains=search)
            serializer = Serializer_News(blog,many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class StrainFilterProduct(APIView):
    def post(self,request):
        try:
            a=[]
            z=[]
            store=request.data.get("store")
            strain=request.data.get("strain")
            for i in strain:
                product=Product.objects.filter(strain=i).filter(Store_id=store)
                if product:
                    serialize=Serializer_Product(product,many=True).data
                    a.append(serialize)
            for j in a:
                for l in j:
                    z.append(l)
            return Response(z)  
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
class DeleteStoreReview(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, id=None):
        try:
            User = get_object_or_404(StoreReview, id=id)
            User.delete()
            return Response({"status": "success", "data": "Deleted"})
        except Exception as e:
            return Response({'error' : str(e)},status=500)



class AddTest(APIView):
    def post(self, request):
        try:
            serializer = Serializer_test(data=request.data, partial=True)
            if serializer.is_valid(): 
                serializer.save()
                return Response({"status": "success","data": serializer.data}, status.HTTP_200_OK)
            else:
                return Response({ "error":serializer.errors},status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class GetTest(APIView):
    def get(self,request):
        try:
            a=Test.objects.all()
            serialize=Serializer_test(a,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class AddandUpdateHelpfullButton(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request):
        try:
            helpfull=request.data.get("helpfull")
            like=HelpfullStoreReview.objects.filter(user=request.user).filter(Review=helpfull).first()
            if like:
                serializer=Serializer_HelpfullStoreReview(like, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save(modified_by=request.user)
                    return Response({"status": "success", "data": serializer.data}, status.HTTP_200_OK)
                return Response(serialize.data)
            else:
                serialize=Serializer_HelpfullStoreReview(data=request.data,partial=True)
                if serialize.is_valid():
                    serialize.save(user=request.user)
                    return Response({"status": "success","data": serialize.data}, status.HTTP_200_OK)
                else:
                    return Response({ "error":serialize.errors},status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class GetHelfullButton(APIView):
    def get(self,request):
        try:
            store=request.data.get("store")
            like=HelpfullStoreReview.objects.filter(user=request.user).filter(Review__Store=store).first()
            serialize=Serializer_HelpfullStoreReview(like,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class GetNet_Weight(APIView):
    def get(self, request, format=None):
        try:
            User = Net_Weight.objects.select_related().all()
            serialize = Serializer_Net_Weight(User, many=True)
            return Response({"data":serialize.data},status=200)

        except Exception as e:
            return Response({'error' : str(e)},status=500)


class WeightFilter(APIView):
    def post(self,request):
        try:
            a=[]
            z=[]
            q=[]
            store=request.data.get("store")
            weight=request.data.get("weight")
            # for i in weight:
            product=Product.objects.filter(Store_id=store) 
            serialize=Serializer_Product(product,many=True).data
            for i in serialize:
                for j in i["Prices"]:
                    for k in j["Price"]:
                        for asd in weight:
                            if asd==k["Weight"]:
                                response={"Product":i["id"],"Unit":k["Unit"]}
                                a.append(response)
                                
            for l in a:
                product=Product.objects.filter(id=l["Product"])
                serialize=Serializer_Product(product,many=True).data
                for m in serialize:
                    z.append(m)
            for o in z:
                if o not in q:
                    q.append(o)
            return Response(q)
        except Exception as e:
            return Response({'error' : str(e)},status=500)

                
class AddHelpfull(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request):
        try:
            z=[]
            userid=request.data.get("userid")
            review=request.data.get("review")
            a=StoreReview.objects.filter(id=review).first()
            
            if userid in a.helpfull:
                a.helpfull.remove(userid)
            else:
                a.helpfull.append(userid)
            l=len(a.helpfull)
            response={"helpfull":a.helpfull,"count":l}
            serialize=StoreReviewSerializer(a,data=response,partial=True)
            if serialize.is_valid():
                serialize.save()
                storeReview={"storeReview":a.id,"user":request.user}
                s=Serializer_UserNotification(data=storeReview,partial=True)
                if s.is_valid():
                    s.save()
            return Response(serialize.data,status=201)
        except Exception as e:
            return Response({'error' : str(e)},status=500)


class AddProductHelpfull(APIView):
    permission_classes = [IsAuthenticated]
    def post(self,request):
        try:

            userid=request.data.get("userid")
            review=request.data.get("review")
            a=Review.objects.filter(id=review).first()
            
            if userid in a.helpfull:
                a.helpfull.remove(userid)
            else:
                a.helpfull.append(userid)
            l=len(a.helpfull)
            response={"helpfull":a.helpfull,"count":l}
            serialize=ReviewSerializer(a,data=response,partial=True)
            if serialize.is_valid():
                serialize.save()
            return Response(serialize.data,status=201)
        except Exception as e:
            return Response({'error' : str(e)},status=500)

class ProductListView(APIView):
    def post(self,request):
        try:
            search=request.data.get("search")
            store=request.data.get("store")
            product=Product.objects.filter(Product_Name__icontains=search).filter(Store_id=store)
            serialize=Serializer_Product(product,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error':str(e)},status=500)


class UnitFilter(APIView):
    def post(self,request):
        try:
            a=[]
            z=[]
            store=request.data.get("store")
            unit=request.data.get("unit")
            product=Product.objects.filter(Store_id=store) 
            serialize=Serializer_Product(product,many=True).data
            for i in serialize:
                for j in i["Prices"]:
                    for k in j["Price"]:
                        # for asd in unit:
                            if unit==True:
                                if k["Unit"]!=None and k["Unit"]!="" and k["Unit"]!=0:
                                    response={"Product":i["id"],"Unit":k["Unit"]}
                                    a.append(response)
                                else:
                                    return Response("No Unit in Product")
                                
            for l in a:
                product=Product.objects.filter(id=l["Product"])
                serialize=Serializer_Product(product,many=True).data
                for m in serialize:
                    z.append(m)
            return Response(z)
        except Exception as e:
            return Response({'error' : str(e)},status=500)

class SearchProductbyBrand(APIView):
    def post(self,request):
        try:
            brand=request.data.get("brand")
            search=request.data.get("search")
            product=Product.objects.filter(Brand_id=brand).filter(Product_Name__icontains=search)
            serialize=Serializer_Product(product,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class GetallProductReviewbyStore(APIView):
    def post(self,request):
        try:
            store=request.data.get("store")
            product=Review.objects.filter(product__Store_id=store)
            serialize=ReviewSerializer(product,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'error':str(e)},status=500)


class GetProductReviewbyUser(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request):
        try:
            a=[]
            s=[]
            product=Review.objects.filter(user=request.user)
            serialize=ReviewSerializer(product,many=True).data
            for i in product:
                z=Product.objects.filter(id=i.product.id)
                serialize1=Serializer_Product(z,many=True).data
                for k in serialize:
                    for j in serialize1:
                        d={"review":k,"Product":j}
                        a.append(d) 
            for l in a:
                if l not in s:
                    s.append(l)
            return Response(s)
        except Exception as e:
            return Response({'error':str(e)},status=500) 

class GetStoreReviewbyUser(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request):
        try:

            product=StoreReview.objects.filter(user=request.user)
            serialize=StoreReviewSerializer(product,many=True).data

            return Response(serialize)
        except Exception as e:
            return Response({'error':str(e)},status=500) 

class OrderSearch(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request):
        try:
            search=request.data.get("search")
            order=Order.objects.filter(OrderId__icontains=search).filter(created_by=request.user)
            order1=Order.objects.filter(Store__Store_Name__icontains=search).filter(created_by=request.user)
            order2=Order.objects.filter(Product__icontains=search).filter(created_by=request.user)
            order3=Order.objects.filter(Store__created_by__Name__icontains=search).filter(created_by=request.user)
            if order:
                serialize=Serializer_Order(order,many=True).data
                return Response(serialize)
            elif order1:
                serialize=Serializer_Order(order1,many=True).data
                return Response(serialize)
            elif order2:
                serialize=Serializer_Order(order2,many=True).data
                return Response(serialize)
            elif order3:
                serialize=Serializer_Order(order3,many=True).data
                return Response(serialize)
            else:
                return Response('No Matching Data Found')
            
            
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        


class UserAlreadyExist(APIView):
    def post(self,request):
        try:
            email = request.data.get("email")
            if email:
                user=User.objects.filter(email=email).filter(user_type="Customer")
                if user.exists():
                    return Response({"email": "Email is already Registered"})
                else:
                    return Response({"email": "Email is Not Registered"})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetUserNotification(APIView):
    def get(self,request):
        try:
            a=[]
            z=[]
            noti=UserNotification.objects.all()
            for i in noti:
                if i.Blog:
                    blog=News.objects.filter(id=i.Blog_id)
                    serialize=Serializer_News(blog,many=True).data
                    a.append(serialize)
            for j in a:
                for k in j:
                    z.append(k)
            return Response({"Blog":z})  
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                

class GetUserNotification(APIView):
    def get(self,request):
        try:
            a=[]
            z=[]
            noti=UserNotification.objects.all()
            for i in noti:
                if i.Blog:
                    if i.lastday == None:
                        d=i.created_at + i.days
                        lastday={"lastday":d}
                        l=UserNotification.objects.filter(id=i.id).first()
                        serialize1=Serializer_UserNotification(l,data=lastday,partial=True)
                        if serialize1.is_valid():
                            serialize1.save()
                    if i.lastday==dt.now():
                        blog=UserNotification.objects.filter(Blog=i.Blog_id).first()    
                        blog.delete()
                    blog=News.objects.filter(id=i.Blog_id)
                    serialize=Serializer_News(blog,many=True).data
                    a.append(serialize)
            for j in a:
                for k in j:
                    z.append(k)
            return Response({"Blog":z})  
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
      
class GetUserNotificationByLogin(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request):
        try:
            z=[]
            q=[]
            noti=UserNotification.objects.all()
            for i in noti:
                if i.lastday == None:
                    d=i.created_at + i.days
                    lastday={"lastday":d}
                    l=UserNotification.objects.filter(id=i.id).first()
                    serialize1=Serializer_UserNotification(l,data=lastday,partial=True)
                    if serialize1.is_valid():
                        serialize1.save()
            
                if i.lastday==dt.now():
                    blog=UserNotification.objects.filter(ProductReview=i.ProductReview).first()    
                    blog.delete()
                a=Review.objects.filter(id=i.ProductReview_id).filter(user=request.user).first()
                if a:
                    if a.Reply != None:
                        seraialize=ReviewSerializer(a).data
                else:
                    seraialize=[]
                if a:
                    if len(a.helpfull) >3:
                        seraialize3=ReviewSerializer(a,many=True).data
                else:
                    seraialize3=[]
                    
                if i.lastday==dt.now():
                    blog=UserNotification.objects.filter(storeReview=i.storeReview).filter(user=request.user).first()    
                    blog.delete()
                s=StoreReview.objects.filter(id=i.storeReview).first()
                if s:
                    if s.Reply != None:
                        seraialize4=StoreReviewSerializer(s,many=True).data
                else:
                    seraialize4=[]
                if s:
                    
                    if len(s.helpfull) >3:
                        seraialize5=StoreReviewSerializer(s,many=True).data
                else:
                    seraialize5=[]
                if i.lastday==dt.now():
                        blog=UserNotification.objects.filter(Blog=i.Blog_id).first()    
                        blog.delete()
                blog=News.objects.filter(id=i.Blog_id)
                serialize2=Serializer_News(blog,many=True).data
                if i.lastday==dt.now():
                        blog=UserNotification.objects.filter(OrderStausUpdate=i.OrderStausUpdate).first()    
                        blog.delete()
                order=Order.objects.filter(OrderId=i.OrderStausUpdate_id).filter(created_by=request.user)
                serialize6=Serializer_Order(order,many=True).data
                if seraialize!=[] or serialize2!=[] or seraialize3!=[] or seraialize4!=[] or seraialize5!=[] or serialize6 !=[]:
                    response={"ProductReview":seraialize,"blog":serialize2,"ProductHelpfull":seraialize3,"StoreReview":seraialize4,"StoreHelpFull":seraialize5,"Order":serialize6,"Notification":i.id}
                    z.append(response)
                else:
                    continue                
                #response={"ProductReview":seraialize,"blog":serialize2,"ProductHelpfull":seraialize3,"StoreReview":seraialize4,"StoreHelpFull":seraialize5,"Order":serialize6,"Notification":i.id}
                #z.append(response)
            for c in z:
                if c not in q:
                    q.append(c)
            return Response(q)     
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ClearNotification(APIView):
    permission_classes=[IsAuthenticated]
    def post(self, request):
        try:
            user=request.user
            Clear=request.data.get("Clear",None)
            if Clear:
                for i in Clear:
                    if i not in user.RemovedNotification:
                        user.RemovedNotification.append(i)
                        user.save()
                        #return Response("Notification Clear")
                    else:
                        continue
                return Response("Notification Clear")

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class GetNewsbyUser(APIView):
    permission_classes=[IsAuthenticated]
    def get(self, request, format=None):
        try:
            z=[]
            User = News.objects.select_related().all()
            serialize=Serializer_News(User,many=True).data
            for i in serialize:
                a=BlogComment.objects.filter(Blog=i["id"]).count()
                b=BlogLike.objects.filter(Blog=i["id"]).filter(like=True).count()
                l=BlogLike.objects.filter(Blog=i["id"]).filter(user=request.user).filter(like=True)
                response={"id":i["id"],"Title":i["Title"],"Description":i["Description"],"username":i["username"],"Image":i["Image"],"Publish_Date":i["Publish_Date"],"likeCount":b,"commentCount":a,"ViewCount":i["ViewCount"],"Liked":l.count()>0}
                z.append(response)
            return Response(z)
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ListProductView(APIView):
    def get(self, request):
        try:
            # Fetch only necessary fields directly from the database
            products = Product.objects.filter(deleted=False).values(
                        "Product_Name", 
                        "id",
                         "Sub_Category_id__category_id__name", 
                         "Sub_Category_id__category_id__id", 
                         "Sub_Category_id__name", 
                         "Sub_Category_id__id"
                        )

            # If no products are found, return an appropriate response
            if not products.exists():
                return Response({"message": "No products available."}, status=status.HTTP_200_OK)

            # Create a list of filtered data
            filtered_data = [
                {
                    "Product_Name": product["Product_Name"],
                    "id": product["id"],
                    "category_name": product["Sub_Category_id__category_id__name"],
                    "category_id": product["Sub_Category_id__category_id__id"],
                    "SubcategoryName": product["Sub_Category_id__name"], 
                    "subcategory_id": product["Sub_Category_id__id"], 
                }
                for product in products 
            ]

            # Return filtered data
            return Response(filtered_data, status=status.HTTP_200_OK)
        
        except Exception as e:
            # Log detailed error message (for debugging purposes)
            print(f"Error occurred: {str(e)}")
            return Response({'error': 'An error occurred while fetching products.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
		


class AllAverage(APIView):
    def get(self,request,id=None):
        try:
            productrating = Review.objects.filter(product__Store_id=id)
            storerating = StoreReview.objects.filter(Store=id)
            totalUser=productrating.count()+storerating.count()
            onestarProductCount=productrating.filter(rating=1).count()
            onestarStoreCount=storerating.filter(rating=1).count()
            twostarProductCount=productrating.filter(rating=2).count()
            twostarStoreCount=storerating.filter(rating=2).count()
            threestarProductCount=productrating.filter(rating=3).count()
            threestarStoreCount=storerating.filter(rating=3).count()
            fourstarProductCount=productrating.filter(rating=4).count()
            fourstarStoreCount=storerating.filter(rating=4).count()
            fivestarProductCount=productrating.filter(rating=5).count()
            fivestarStoreCount=storerating.filter(rating=5).count()
            sum=(onestarProductCount+twostarProductCount+threestarProductCount+fourstarProductCount+fivestarProductCount+onestarStoreCount+twostarStoreCount+threestarStoreCount+fourstarStoreCount+fivestarStoreCount)            
            OneStar=((onestarProductCount+onestarStoreCount)/sum)*100
            TwoStar=((twostarProductCount+twostarStoreCount)/sum)*100
            ThreeStar=((threestarProductCount+threestarStoreCount)/sum)*100
            FourStar=((fourstarProductCount+fourstarStoreCount)/sum)*100
            FiveStar=((fivestarProductCount+fivestarStoreCount)/sum)*100
            
            AverageReview=(1*OneStar+2*TwoStar+3*ThreeStar+4*FourStar+5*FiveStar)/(OneStar+TwoStar+ThreeStar+FourStar+FiveStar)

            return Response({"OneStar":round(OneStar,0),"TwoStar":round(TwoStar,0),"ThreeStar":round(ThreeStar,0),"FourStar":round(FourStar,0),"FiveStar":round(FiveStar,0),"AverageReview":round(AverageReview,2),"TotalReview":totalUser})
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AverageofProduct(APIView):
    def get(self,request,id=None):
        try:
            productrating = Review.objects.filter(product__Store_id=id)
            totalUser=productrating.count()
            onestarProductCount=productrating.filter(rating=1).count()
            twostarProductCount=productrating.filter(rating=2).count()
            threestarProductCount=productrating.filter(rating=3).count()
            fourstarProductCount=productrating.filter(rating=4).count()
            fivestarProductCount=productrating.filter(rating=5).count()
            sum=(onestarProductCount+twostarProductCount+threestarProductCount+fourstarProductCount+fivestarProductCount)            
            OneStar=((onestarProductCount)/sum)*100
            TwoStar=((twostarProductCount)/sum)*100
            ThreeStar=((threestarProductCount)/sum)*100
            FourStar=((fourstarProductCount)/sum)*100
            FiveStar=((fivestarProductCount)/sum)*100
            
            AverageReview=(1*OneStar+2*TwoStar+3*ThreeStar+4*FourStar+5*FiveStar)/(OneStar+TwoStar+ThreeStar+FourStar+FiveStar)

            return Response({"OneStar":round(OneStar,0),"TwoStar":round(TwoStar,0),"ThreeStar":round(ThreeStar,0),"FourStar":round(FourStar,0),"FiveStar":round(FiveStar,0),"AverageReview":round(AverageReview,2),"TotalReview":totalUser})
        except Exception as e:
            return Response({'error' : str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)




class PromoCodeCheck(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            minimumorderquantity=0
            promocode = request.data.get("promocode")
            store = request.data.get('store')
            date = dt.strptime(request.data.get('date'), '%Y-%m-%d').date()
            coupon = Coupon.objects.filter(Store=store, CouponCode=promocode).first()
            if coupon:
                if coupon.DiscountType == 'PercentageDiscount':
                    if coupon.EndDate and not (coupon.StartDate < date < coupon.EndDate):
                        return Response("Coupon is Not Valid", status=status.HTTP_400_BAD_REQUEST)
                    if len(coupon.SpecificCustomer)!=0:
                        for i in coupon.SpecificCustomer:
                            if i !=request.user.id:
                                return Response(f"This Coupon is Not Valid for {request.user.username}", status=status.HTTP_406_NOT_ACCEPTABLE)
                    carts = AddtoCart.objects.filter(created_by=request.user.id)
                    for i in carts:
                        if coupon.OrderCondition=="OrderQuantity":
                            for j in i.Product_id.copuon:
                                if j["id"]==coupon.id:
                                    minimumorderquantity+=i.Cart_Quantity
                    if coupon.OrderCondition=="OrderQuantity":
                        if minimumorderquantity<coupon.MinimumOrderQuantity:
                            return Response("Minimum order quantity is not fulfill coupon requirement", status=status.HTTP_406_NOT_ACCEPTABLE)
                    cart_total = carts.aggregate(total=Sum('TotalPrice'))['total'] or 0
                    if coupon.MinimumOrderValue and cart_total < coupon.MinimumOrderValue:
                        return Response(f"Add upto {coupon.MinimumOrderValue} to apply this coupon", status=status.HTTP_406_NOT_ACCEPTABLE)
                    allproduct=[]
                    if coupon.AllProducts==True:
                        products=Product.objects.filter(Store_id_id=store)
                        for product in products:
                            for coup in product.copuon:
                                if coup["id"]==coupon.id:
                                    allproduct.append(product.id)
                    All_Products = set(allproduct)
                    specific_products = set(coupon.SpecificProducts)
                    specific_categories = set(coupon.SpecificCategories)
                    for cart in carts:
                        product_id = cart.Product_id_id
                        category_id = cart.Product_id.Sub_Category_id.category_id_id
                        if product_id in specific_products or category_id in specific_categories or product_id in All_Products:
                            if coupon.MaximumDiscount!=0:
                                discount = min(cart.TotalPrice * coupon.PercentageAmount / 100, coupon.MaximumDiscount)
                                cart.DiscountedAmount = cart.TotalPrice - discount
                                cart.Coupon=promocode
                                cart.save()
                            else:
                                discount = (cart.TotalPrice * coupon.PercentageAmount / 100)
                                cart.DiscountedAmount = cart.TotalPrice - discount
                                cart.Coupon=promocode
                                cart.save()
                        else:
                            cart.DiscountedAmount = 0
                            cart.Coupon=""
                            cart.free=""
                            cart.save()
                        
                    return Response("Coupon successfully used", status=status.HTTP_200_OK)
                    
                elif coupon.DiscountType == 'FlatDiscount':
                    if coupon.EndDate and not (coupon.StartDate < date < coupon.EndDate):
                        return Response("Coupon is Not Valid", status=status.HTTP_400_BAD_REQUEST)
                    if len(coupon.SpecificCustomer)!=0:
                        for i in coupon.SpecificCustomer:
                            if i !=request.user.id:
                                return Response(f"This Coupon is Not Valid for {request.user.username}", status=status.HTTP_406_NOT_ACCEPTABLE)
                                
                    carts = AddtoCart.objects.filter(created_by=request.user.id)
                    for i in carts:
                        if coupon.OrderCondition=="OrderQuantity":
                            for j in i.Product_id.copuon:
                                if j["id"]==coupon.id:
                                    minimumorderquantity+=i.Cart_Quantity
                    if coupon.OrderCondition=="OrderQuantity":
                        if minimumorderquantity<coupon.MinimumOrderQuantity:
                            return Response("Minimum order quantity is not fulfill coupon requirement", status=status.HTTP_406_NOT_ACCEPTABLE)
                    cart_total = carts.aggregate(total=Sum('TotalPrice'))['total'] or 0
                    if coupon.MinimumOrderValue and cart_total < coupon.MinimumOrderValue:
                        return Response(f"Add upto {coupon.MinimumOrderValue} to apply this coupon", status=status.HTTP_406_NOT_ACCEPTABLE)
                    allproduct=[]
                    if coupon.AllProducts==True:
                        products=Product.objects.filter(Store_id_id=store)
                        for product in products:
                            for coup in product.copuon:
                                if coup["id"]==coupon.id:
                                    allproduct.append(product.id)
                    All_Products = set(allproduct)
                    
                    specific_products = set(coupon.SpecificProducts)
                    specific_categories = set(coupon.SpecificCategories)
                     
                    for cart in carts:
                        product_id = cart.Product_id_id
                        category_id = cart.Product_id.Sub_Category_id.category_id_id

                        if product_id in specific_products or category_id in specific_categories or product_id in All_Products:
                            cart.DiscountedAmount = cart_total - coupon.FlatPercent
                            cart.Coupon=promocode
                            cart.save()
                            return Response("Coupon successfully used", status=status.HTTP_200_OK)
                        else:
                            cart.DiscountedAmount = 0
                            cart.Coupon=""
                            cart.free=""
                            cart.save()
                        
                    return Response("Coupon successfully used", status=status.HTTP_200_OK)
                
                elif coupon.DiscountType == 'BuyXgetYFree':
                    if coupon.EndDate and not (coupon.StartDate < date < coupon.EndDate):
                        return Response("Coupon is Not Valid", status=status.HTTP_400_BAD_REQUEST)
                    if len(coupon.SpecificCustomer)!=0:
                        for i in coupon.SpecificCustomer:
                            if i !=request.user.id:
                                return Response(f"This Coupon is Not Valid for {request.user.username}", status=status.HTTP_406_NOT_ACCEPTABLE)
                    
                    carts = AddtoCart.objects.filter(created_by=request.user.id).order_by('TotalPrice')
                    cart_total = carts.aggregate(total=Sum('Cart_Quantity'))['total'] or 0
                    sorted_a = sorted(carts, key=lambda x: x.Price["SalePrice"])
                    buyxgety=coupon.Buy+coupon.Get
                    if len(carts)>=buyxgety or cart_total>=buyxgety:
                        allproduct=[]
                        if coupon.AllProducts==True:
                            products=Product.objects.filter(Store_id_id=store)
                            for product in products:
                                for coup in product.copuon:
                                    if coup["id"]==coupon.id:
                                        allproduct.append(product.id)
                        All_Products = set(allproduct)
                        specific_products = set(coupon.SpecificProducts)
                        specific_categories = set(coupon.SpecificCategories)
                        for cart in sorted_a:
                            product_id = cart.Product_id_id
                            category_id = cart.Product_id.Sub_Category_id.category_id_id
                            if product_id in specific_products or category_id in specific_categories or product_id in All_Products:
                                
                                for l in sorted_a:
                                    if l.Cart_Quantity>1:
                                        z=l.TotalPrice-l.Price["SalePrice"]
                                        l.DiscountedAmount=z
                                        l.Coupon=promocode
                                        l.free=str(coupon.Get)
                                        l.save()
                                        return Response("Coupon successfully used", status=status.HTTP_200_OK)
                                    else:
                                        z=l.Price["SalePrice"]
                                        l.DiscountedAmount=z
                                        l.Coupon=promocode
                                        l.free=str(coupon.Get)
                                        l.save()
                                        return Response("Coupon successfully used", status=status.HTTP_200_OK)
                            else:
                                for l in sorted_a:
                                    l.DiscountedAmount=0
                                    l.Coupon=""
                                    l.free=""
                                    l.save()
                                    return Response("Coupon successfully used", status=status.HTTP_200_OK)
                    else:
                        return Response(f"Coupon is not fulfill coupon requirements minimum requirement {buyxgety}", status=status.HTTP_406_NOT_ACCEPTABLE)
                else:
                    return Response("No Coupon Found", status=status.HTTP_400_BAD_REQUEST)
                
            else:
                return Response("No Coupon Found", status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class RemovePromocode(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request):
        try:
            carts=AddtoCart.objects.filter(created_by=request.user.id)
            if carts:
                for cart in carts:
                    cart.DiscountedAmount=0
                    cart.Coupon=""
                    cart.free=""
                    cart.save()
                return Response("Coupon Removed")
            else:
                return Response("Add some product to your cart first",status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error':str(e)},status=500) 


class getsubcategorybycategoryname(APIView):
    def get(self,request,name=None):
        try:
            category=SubCategory.objects.filter(category_id__name=name)
            serialize=Serializer_SubCategory(category,many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'Error':str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetAllSubCategoriesForSitemap(APIView):
    def get(self, request, format=None):
        try:
            User = SubCategory.objects.select_related().all()
            serialize = Serializer_SubCategory(User, many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'Error':str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class NewsbyCategorybyCANNABISNEWS(APIView):
    def get(self, request, format=None):
        try:
            User = News.objects.filter(Category_id=1)
            serialize = Serializer_News(User, many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'Error':str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class NewsbyCategorybyBlog(APIView):
    def get(self, request, format=None):
        try:
            User = News.objects.filter(Category_id=2)
            serialize = Serializer_News(User, many=True)
            return Response(serialize.data)
        except Exception as e:
            return Response({'Error':str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class WebpageDescriptionDispensary(APIView):
    def post(self,request):
        try:
            Country=request.data.get("Country")
            State=request.data.get("State",None)
            City=request.data.get("City",None)
            data=Webpagedescription.objects.filter(Country=Country,State=State,City=City,Type="dispensary",deleted=False).first()
            if data:
                serialize=Serializer_Webpagedescription(data)
                return Response(serialize.data)
            else:
                return Response([])
        except Exception as e:
            return Response({'Error':str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class WebpageDescriptionDeliveries(APIView):
    def post(self,request):
        try:
            Country=request.data.get("Country")
            State=request.data.get("State",None)
            City=request.data.get("City",None)
            data=Webpagedescription.objects.filter(Country=Country,State=State,City=City,Type="delivery",deleted=False).first()
            if data:
                serialize=Serializer_Webpagedescription(data)
                return Response(serialize.data)
            else:
                return Response([])
        except Exception as e:
            return Response({'Error':str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)



from django.db.models import Count
class Top10DispensaryProduct(APIView):
        
    def get(self, request):
        try:
            # Filter stores of type 'dispensary'
            dispensary_stores = Stores.objects.filter(Store_Type='dispensary')

            # Filter orders with status 'delivered' and related to the filtered stores
            delivered_orders = Order.objects.filter(Store__in=dispensary_stores, Order_Status='delivered')

            # Extract product IDs from the JSON field in delivered orders
            product_ids = []
            for order in delivered_orders:
                if order.Product:
                    product_ids.extend(order.Product.get('ids', []))  # Assuming your JSON structure

            # Remove duplicates
            product_ids = list(set(product_ids))

            # Convert IDs to integers (if they are stored as strings in JSON)
            product_ids = [int(pid) for pid in product_ids]

            # Filter products based on the obtained product IDs and get the top 10 by count
            top_products = Product.objects.filter(id__in=product_ids).annotate(order_count=Count('id')).order_by('-order_count')[:10]

            # Serialize the products
            serializer = Serializer_Product(top_products, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
