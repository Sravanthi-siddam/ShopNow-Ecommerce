from django.db import models
from .category import Category

class Product(models.Model):
    name=models.CharField(max_length=20)
    price=models.IntegerField(default=0)
    category=models.ForeignKey(Category,on_delete=models.CASCADE,default=1)
    description=models.CharField(max_length=200,default=" ",blank=True,null=True)
    image=models.ImageField(upload_to='upload/products/')


    @staticmethod
    def get_all_products():
        return Product.objects.all()

    @staticmethod
    def get_all_product_by_category_name(category_name):
        if category_name:
            return Product.objects.filter(category=category_name)
        else:
            return Product.get_all_products()
        
    








    def __str__(self):
        return self.name
