from rest_framework import serializers
from .models import Post, Category
from django.contrib.auth.models import User

class CategorySerializer(serializers.ModelSerializer):
    posts_count = serializers.SerializerMethodField()  # Campo calculado
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'posts_count', 'created_at']
    
    def get_posts_count(self, obj):
        # Cuenta cuántos posts tiene esta categoría
        return obj.posts.filter(is_published=True).count()

class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name']

class PostListSerializer(serializers.ModelSerializer):
    # Para mostrar nombres legibles en lugar de IDs
    author_name = serializers.CharField(source='author.username', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = Post
        fields = [
            'id', 'title', 'slug', 'author_name', 
            'category_name', 'is_published', 'created_at'
        ]

class PostDetailSerializer(serializers.ModelSerializer):
    # Para el detalle completo del post
    author = AuthorSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    
    class Meta:
        model = Post
        fields = [
            'id', 'title', 'slug', 'content', 'author', 
            'category', 'is_published', 'created_at', 'updated_at'
        ]

class PostCreateUpdateSerializer(serializers.ModelSerializer):
    # Para crear/editar posts
    class Meta:
        model = Post
        fields = ['title', 'content', 'category', 'is_published']
    
    def validate_title(self, value):
        # Validación personalizada
        if len(value) < 5:
            raise serializers.ValidationError("El título debe tener al menos 5 caracteres")
        return value