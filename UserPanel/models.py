

from django.contrib.postgres.fields import ArrayField

from django.db import models
from AdminPanel.models import *

class AddtoCart(models.Model):
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE)
    Cart_Quantity=models.BigIntegerField(default=1)
    Product_id=models.ForeignKey(Product,on_delete=models.CASCADE,null=True)
    Store_id=models.ForeignKey(Stores,on_delete=models.CASCADE)
    Image_id=models.ForeignKey(ProductImage,on_delete=models.CASCADE,null=True)
    Price=models.JSONField()
    TotalPrice=models.IntegerField(null=True)
    Brand_Id=models.ForeignKey(Brand,on_delete=models.CASCADE,null=True)    
    category=models.CharField(max_length=100,null=True)
    Sub_Category_id=models.ForeignKey(SubCategory,on_delete=models.CASCADE,null=True)
    CouponField=models.JSONField(null=True)
    CustomerGets=models.JSONField(null=True)
    Country=models.CharField(max_length=100,null=True)
    State=models.CharField(max_length=100,null=True)
    City=models.CharField(max_length=100,null=True)
#    DiscountedAmount=models.FloatField(default=0.0)
    DiscountedAmount=models.DecimalField(max_digits=10, decimal_places=2,default=0.0)
    Coupon=models.CharField(max_length=20,default="")
    free=models.CharField(max_length=500,default="")

    def get_total(self):
        return round(float(self.Price["SalePrice"]) * float(self.Cart_Quantity))

    def save(self, *args, **kwargs):
        self.TotalPrice = self.get_total()
        super().save(*args, **kwargs)

from datetime import datetime
#import uuid
class Order(models.Model):
    Country=models.CharField(max_length=256,blank=False,null=False)
    State=models.CharField(max_length=256,blank=False,null=False)
    City=models.CharField(max_length=256,blank=False,null=False)
    DeliveryTime=models.CharField(max_length=100,null=True,blank=True)
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE)
    OrderId=models.AutoField(primary_key=True)
    IdCard=models.ImageField(upload_to='media/IdCard')
    FirstName=models.CharField(max_length=100)
    LastName=models.CharField(max_length=100)
    DateOfBirth=models.CharField(max_length=500)
    MobileNo=models.CharField(max_length=50)
    MedicalMarijuanaNumber=models.CharField(max_length=20)
    Order_Status=models.CharField(choices=OrderStatus,max_length=100,default="Pending")
    subtotal = models.DecimalField(max_digits=5000, decimal_places=2, default=0.00)
    Address=models.CharField(max_length=5000,null=True,blank=True)
    Store=models.ForeignKey(Stores,on_delete=models.CASCADE)
    Product=models.JSONField(null=True)
    OrderDate=models.DateTimeField(auto_now_add=True)
    Order_Type=models.CharField(choices=OrderType,max_length=100,default="Delivery")
    DiscountedAmount=models.DecimalField(max_digits=10, decimal_places=2,default=0.0)

class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(default=0)
    Title=models.CharField(max_length=500,default=None,null=True,blank=True)
    comment = models.TextField(null=True,default=None,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    Reply=models.TextField(null=True)
    VendorName=models.CharField(max_length=500,default=None,null=True)
    ReplyTime=models.CharField(max_length=500,default=None,null=True)
    VendorImage=models.CharField(max_length=9999,default=None,null=True)    
    helpfull=models.JSONField(default=list,null=True)
    count=models.IntegerField(default=0)
    #images = ArrayField(models.ImageField(upload_to='media/reviewImages'), blank=True, null=True)
    #videos = ArrayField(models.FileField(upload_to='media/reviewVideo'), blank=True, null=True)

class ReviewImage(models.Model):
    review=models.ForeignKey(Review, on_delete=models.CASCADE, related_name='images')
    image=models.ImageField(upload_to='media/ReviewImage')
    
class ReviewVideo(models.Model):
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='videos')
    video = models.FileField(upload_to='media/ReviewVideo')



class Wishlist(models.Model):
    product=models.ForeignKey(Product,on_delete=models.CASCADE)
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE)


class BlankImage(models.Model):
    Image=models.ImageField(upload_to='media/BlankImage',null=True)


class BlogComment(models.Model):
    Blog = models.ForeignKey(News, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class BlogLike(models.Model):
    Blog = models.ForeignKey(News, on_delete=models.CASCADE)
    user= models.ForeignKey(User, on_delete=models.CASCADE)
    like=models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


class BlogView(models.Model):
    ViewCount=models.IntegerField()
    blog=models.ForeignKey(News,on_delete=models.CASCADE,null=True)


class StoreReview(models.Model):
    Store = models.ForeignKey(Stores, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(default=0)
    Title=models.CharField(max_length=500,null=True,blank=True)
    comment = models.TextField(null=True,default=None,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    Reply=models.TextField(null=True)
    VendorName=models.CharField(max_length=500,default=None,null=True)
    ReplyTime=models.CharField(max_length=500,default=None,null=True)
    VendorImage=models.CharField(max_length=9999,default=None,null=True)
    helpfull=models.JSONField(default=list,null=True)
    count=models.IntegerField(default=0)

class StoreReviewImage(models.Model):
    review=models.ForeignKey(StoreReview, on_delete=models.CASCADE, related_name='images')
    image=models.ImageField(upload_to='media/StoreReview')
    
class StoreReviewVideo(models.Model):
    review = models.ForeignKey(StoreReview, on_delete=models.CASCADE, related_name='videos')
    video = models.FileField(upload_to='media/StoreReview')



class UserProfileOrderDetails(models.Model):
    IdCard=models.ImageField(upload_to='media/IdCard')
    FirstName=models.CharField(max_length=100)
    LastName=models.CharField(max_length=100)
    DateOfBirth=models.CharField(max_length=500)
    MobileNo=models.CharField(max_length=50)
    MedicalMarijuanaNumber=models.CharField(max_length=20)
    Email=models.EmailField()
    user=models.ForeignKey(User,on_delete=models.CASCADE)


class SiteMap(models.Model):
    Xml=models.JSONField(null=True)


class ReplyonStoreReview(models.Model):
    Review=models.ForeignKey(StoreReview,on_delete=models.CASCADE)
    reply=models.TextField()
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    
    

class Test(models.Model):
    file=models.FileField(upload_to='media/test`')


import datetime
# from datetime import datetime
class UserNotification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE,null=True)
    Blog= models.ForeignKey(News, on_delete=models.CASCADE,null=True)
    Coupon=models.ForeignKey(Coupon,on_delete=models.CASCADE,null=True)
    ProductReview=models.ForeignKey(Review ,on_delete=models.CASCADE,null=True)
    storeReview=models.ForeignKey(StoreReview,on_delete=models.CASCADE,null=True)
    OrderStausUpdate=models.ForeignKey(Order,on_delete=models.CASCADE,null=True)
    Instock=models.ForeignKey(Product,on_delete=models.CASCADE,related_name="InstockNotify",null=True)
    created_at=models.DateField(auto_now=True)
    days=datetime.timedelta(days=30)
    lastday=models.DateField(null=True)
