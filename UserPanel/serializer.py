
from rest_framework import serializers
from AdminPanel.models import *
from .models import *
from AdminPanel.serializer import *

class Serializer_FilterStore(serializers.ModelSerializer):
    name=serializers.CharField(source='Store_Name')

    class Meta:
      model=Stores
      fields=['name','id']




class Serializer_FilterBrand(serializers.ModelSerializer):

    class Meta:
      model=Brand
      fields=['name','id']

class RegisterUserSerializer(serializers.ModelSerializer):
  class Meta:
    model = User
    fields = ('username', 'password','email','user_type')
   

  def create(self, validated_data):
    user = User.objects.create(
      username=validated_data['username'],
      email=validated_data['email'],
      user_type=validated_data['user_type'],

    )
    user.set_password(validated_data['password'])
    user.save()
    return user


class Serializer_AddtoCart(serializers.ModelSerializer):
  username=serializers.ReadOnlyField(source='created_by.username')
  StoreName=serializers.ReadOnlyField(source='Store_id.Store_Name')
  ProductName=serializers.ReadOnlyField(source='Product_id.Product_Name')
  Image=serializers.ImageField(source='Image_id.image')
  StoreDelivery= serializers.ReadOnlyField(source='Store_id.Delivery')
  StorePickup= serializers.ReadOnlyField(source='Store_id.StoreFront')
  StoreCurbsidePickup= serializers.ReadOnlyField(source='Store_id.CurbSide_Pickup')
  StoreAddress= serializers.ReadOnlyField(source='Store_id.Store_Address')
  StoreHours= serializers.ReadOnlyField(source='Store_id.Hours')
  StoreCurbSidePickupHours= serializers.ReadOnlyField(source='Store_id.CurbSidePickupHours')
  Brand_Name=serializers.ReadOnlyField(source='Brand_Id.name') 
  SubcategoryName=serializers.ReadOnlyField(source='Sub_Category_id.name') 
  class Meta:
    model=AddtoCart
    fields='__all__'
    extra_kwargs = {'created_by': {'default': serializers.CurrentUserDefault()}}       
      
  
    
class Serializer_Order(serializers.ModelSerializer):
  StoreName=serializers.ReadOnlyField(source='Store.Store_Name')
  SellerName=serializers.ReadOnlyField(source='Store.created_by.username')
  username=serializers.ReadOnlyField(source='created_by.username')
  email=serializers.ReadOnlyField(source='created_by.email')
  UserProfileImage=serializers.ReadOnlyField(source='created_by.image.url')
  StoreImages = serializers.SerializerMethodField()

  def get_StoreImages(self, instance):
      store = instance.Store
      if store and store.Store_Image:
          return store.Store_Image.url
      else:
          return None
  class Meta:
    model=Order
    fields='__all__'
    extra_kwargs = {'created_by': {'default': serializers.CurrentUserDefault()}} 




from django.contrib.auth import authenticate   
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(style={"input_type": "password"},)

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        user = authenticate(email=email, password=password)

        if not user:
            raise serializers.ValidationError('Invalid Email or Password !')

        attrs['Customer'] = user
        return attrs


class Serializer_SubCategoryName(serializers.ModelSerializer):
  category_name = serializers.CharField(source='category_id.name', read_only=True)
  class Meta:
    model=SubCategory
    fields='__all__'
    
class Serializer_CategoryName(serializers.ModelSerializer):
  subcategories=Serializer_SubCategory(many=True, read_only=True)
  class Meta:
    model=Category
    fields='__all__'

class CommentSerializer(serializers.ModelSerializer):
    username=serializers.ReadOnlyField(source='user.username')
    image=serializers.ReadOnlyField(source='user.image.url')
    class Meta:
        model = BlogComment 
        fields = '__all__'
        extra_kwargs = {'user': {'default': serializers.CurrentUserDefault()}}
        
class LikeSerializer(serializers.ModelSerializer):
    username=serializers.ReadOnlyField(source='user.username')
    class Meta:
        model = BlogLike
        fields = '__all__'
        extra_kwargs = {'user': {'default': serializers.CurrentUserDefault()}}



#class ReviewSerializer(serializers.ModelSerializer):
#    username=serializers.ReadOnlyField(source='user.username')
#    Email=serializers.ReadOnlyField(source='user.email')
#    userImage=serializers.ReadOnlyField(source='user.image.url')
#    ProductName=serializers.ReadOnlyField(source='product.Product_Name')
#    StoreName=serializers.ReadOnlyField(source='product.Store_id.Store_Name')
#    Reviewtype = serializers.ReadOnlyField(default='ProductReview')
#    images = serializers.ListField(child=serializers.CharField(allow_null=True), allow_empty=True, required=False)
#    videos = serializers.ListField(child=serializers.CharField(allow_null=True), allow_empty=True, required=False)
#    class Meta:
#        model = Review
#        fields = '__all__'
#        extra_kwargs = {'user': {'default': serializers.CurrentUserDefault()}}
#from django.core.files.uploadedfile import InMemoryUploadedFile
#import io

class Serializer_ReviewVideo(serializers.ModelSerializer):
  class Meta:
    model=ReviewVideo
    fields=('id','video')
    
class Serializer_ReviewImage(serializers.ModelSerializer):
  class Meta:
    model=ReviewImage
    fields=('id','image')

from django.core.files.uploadedfile import InMemoryUploadedFile,TemporaryUploadedFile

    
class ReviewSerializer(serializers.ModelSerializer):
    comments = CommentSerializer(many=True, read_only=True)
    username = serializers.ReadOnlyField(source='user.username')
    userImage = serializers.ReadOnlyField(source='user.image.url')
    Email = serializers.ReadOnlyField(source='user.email')
    ProductName = serializers.ReadOnlyField(source='product.Product_Name')
    ProductId = serializers.ReadOnlyField(source='product.id')
    StoreName = serializers.ReadOnlyField(source='product.Store_id.Store_Name')
    Reviewtype = serializers.ReadOnlyField(default='ProductReview')
    images = Serializer_ReviewImage(many=True, read_only=True)
    videos = Serializer_ReviewVideo(many=True, read_only=True)
    multipleimages = serializers.ListField(child=serializers.ImageField(), allow_empty=True, required=False)
    multiplevideos = serializers.ListField(child=serializers.FileField(), allow_empty=True, required=False)

    class Meta:
        model = Review
        fields = '__all__'
        extra_kwargs = {'user': {'default': serializers.CurrentUserDefault()}}

    def create(self, validated_data):
        images_data = validated_data.pop('multipleimages', [])
        videos_data = validated_data.pop('multiplevideos', [])

        review = Review.objects.create(**validated_data)

        for image_data in images_data:
            ReviewImage.objects.create(review=review, image=image_data)
            

        for video_data in videos_data:
          if isinstance(video_data, (InMemoryUploadedFile, TemporaryUploadedFile)):
                ReviewVideo.objects.create(review=review, video=video_data)
          else:
              # Handle non-file data gracefully (optional)
              pass
        #     ReviewVideo.objects.create(review=review, video=video_data)

        return review

    def update(self, instance, validated_data):
        images_data = validated_data.pop('multipleimages', [])
        videos_data = validated_data.pop('multiplevideos', [])
        self._create_images(instance, images_data)
        self._create_videos(instance, videos_data)
        return super().update(instance, validated_data)

    def _create_images(self, review, images_data):
        for image_data in images_data:
            ReviewImage.objects.create(review=review, image=image_data)

    def _create_videos(self, review, videos_data):
        for video_data in videos_data:
            ReviewVideo.objects.create(review=review, video=video_data)



class UserProfileSerializer(serializers.ModelSerializer):
  class Meta:
    model = User
    fields = ["email","id","username","Gender",'DateOfBirth','DeliveryAddress','MedicalCardNumber','MedicalCardExpire','MedicalCardState','EmailBoolean','NewsLetter','ReviewSuggestions','PushNotification','Recommendations','Savings','OrderupdatePushNotification','OrderupdateSMSNotifications','image','MobilePhone','PhotoId','googlelink','RemovedNotification','created_at']
    
    
class Serializer_Wishlist(serializers.ModelSerializer):
  username=serializers.ReadOnlyField(source='created_by.username')
  ProductName=serializers.ReadOnlyField(source='product.Product_Name')
  Price=serializers.ReadOnlyField(source='product.Price')
  Image=serializers.ReadOnlyField(source='Image_id.image')
  class Meta:
    model=Wishlist
    fields='__all__'
    extra_kwargs = {'created_by': {'default': serializers.CurrentUserDefault()}} 


class Serializer_BlankImage(serializers.ModelSerializer):
  class Meta:
    model=BlankImage
    fields='__all__'


class Serializer_BlogView(serializers.ModelSerializer):
  class Meta:
    model=BlogView
    fields='__all__'

class Serializer_StoreReviewVideo(serializers.ModelSerializer):
  class Meta:
    model=StoreReviewVideo
    fields=('id','video')
    
class Serializer_StoreReviewImage(serializers.ModelSerializer):
  class Meta:
    model=StoreReviewImage
    fields=('id','image')
    

class StoreReviewSerializer(serializers.ModelSerializer):
    username=serializers.ReadOnlyField(source='user.username')
    StoreName=serializers.ReadOnlyField(source='Store.Store_Name')
    Email=serializers.ReadOnlyField(source='user.email')
    Reviewtype = serializers.ReadOnlyField(default='StoreReview')
    images = Serializer_StoreReviewImage(many=True, read_only=True)
    videos = Serializer_StoreReviewVideo(many=True, read_only=True)
    multipleimages = serializers.ListField(child=serializers.ImageField(), allow_empty=True, required=False)
    multiplevideos = serializers.ListField(child=serializers.FileField(), allow_empty=True, required=False)
    # StoreImage=serializers.ReadOnlyField(source='Store.Store_Image')
    userImage=serializers.ReadOnlyField(source='user.image.url')
    class Meta:
        model = StoreReview
        fields = '__all__'
        extra_kwargs = {'user': {'default': serializers.CurrentUserDefault()}}
        
    def create(self, validated_data):
        images_data = validated_data.pop('multipleimages',[])
        videos_data=validated_data.pop('multiplevideos',[])
        
        review = StoreReview.objects.create(**validated_data)

        for image_data in images_data:
            StoreReviewImage.objects.create(review=review, image=image_data)

        for video_data in videos_data:
            StoreReviewVideo.objects.create(review=review, video=video_data)

        return review
    def update(self, instance, validated_data):
        images_data = validated_data.pop('multipleimages', [])
        videos_data = validated_data.pop('multiplevideos', [])
        self._create_images(instance, images_data)
        self._create_VIDEOS(instance,videos_data)
        return super().update(instance, validated_data)
    
    def _create_images(self, review, images_data):
        for image_data in images_data:
            StoreReviewImage.objects.create(review=review, image=image_data)
    def _create_VIDEOS(self, review, videos_data):
        for video_data in videos_data:
            StoreReviewVideo.objects.create(review=review, video=video_data)

class Serializer_UserProfileOrderDetails(serializers.ModelSerializer):
  username=serializers.ReadOnlyField(source='user.username')
  class Meta:
    model=UserProfileOrderDetails
    fields='__all__'
    
    
class Serializer_SiteMap(serializers.ModelSerializer):
  class Meta:
    model=SiteMap
    fields='__all__'


class Serializer_ReplyonStoreReview(serializers.ModelSerializer):
  username=serializers.ReadOnlyField(source='user.username')
  review=serializers.ReadOnlyField(source='Review.Title')
  comment=serializers.ReadOnlyField(source='Review.comment')
  Store_Name=serializers.ReadOnlyField(source='Review.Store.Store_Name')
  Store=serializers.ReadOnlyField(source='Review.Store.id')
  rating=serializers.ReadOnlyField(source='Review.rating')
  class Meta:
    model=ReplyonStoreReview
    fields='__all__'
    extra_kwargs = {'user': {'default': serializers.CurrentUserDefault()}}   


#class Serializer_HelpfullStoreReview(serializers.ModelSerializer):
#  username=serializers.ReadOnlyField(source='user.username')
  #review=serializers.ReadOnlyField(source='Review.Title')
  #comment=serializers.ReadOnlyField(source='Review.comment')
  #Store_Name=serializers.ReadOnlyField(source='Review.Store.Store_Name')
  #Store=serializers.ReadOnlyField(source='Review.Store')
 # class Meta:
 #   model=HelpfullStoreReview
 #   fields='__all__' 
 #   extra_kwargs = {'user': {'default': serializers.CurrentUserDefault()}}


class Serializer_test(serializers.ModelSerializer):
  class Meta:
    model=Test
    fields='__all__'


class Serializer_UserNotification(serializers.ModelSerializer):
  BlogTittle=serializers.ReadOnlyField(source='Blog.Title')
  StoreImages=serializers.ReadOnlyField(source='OrderStausUpdate.Store.Store_Image.url')
  class Meta:
    model=UserNotification
    fields='__all__'
    extra_kwargs = {'user': {'default': serializers.CurrentUserDefault()}}
