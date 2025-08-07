from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Post, Category
from .serializers import (
    PostListSerializer, 
    PostDetailSerializer, 
    PostCreateUpdateSerializer,
    CategorySerializer
)

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]  # Solo autenticados pueden crear/editar

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related('author', 'category').filter(is_published=True)
    permission_classes = [IsAuthenticatedOrReadOnly]
    lookup_field = 'slug'  # Usar slug en URLs en lugar de ID
    
    def get_serializer_class(self):
        # Diferentes serializers según la acción
        if self.action == 'list':
            return PostListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return PostCreateUpdateSerializer
        else:  # retrieve (detalle)
            return PostDetailSerializer
    
    def perform_create(self, serializer):
        # Asignar automáticamente el autor
        serializer.save(author=self.request.user)
    
    @action(detail=False, methods=['get'])
    def my_posts(self, request):
        # Endpoint personalizado: /api/posts/my_posts/
        if not request.user.is_authenticated:
            return Response({'error': 'Authentication required'}, 
                          status=status.HTTP_401_UNAUTHORIZED)
        
        posts = Post.objects.filter(author=request.user)
        serializer = PostListSerializer(posts, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def toggle_publish(self, request, slug=None):
        # Endpoint personalizado: /api/posts/{slug}/toggle_publish/
        post = self.get_object()
        
        # Solo el autor puede cambiar el estado
        if post.author != request.user:
            return Response({'error': 'Permission denied'}, 
                          status=status.HTTP_403_FORBIDDEN)
        
        post.is_published = not post.is_published
        post.save()
        
        return Response({
            'message': f'Post {"published" if post.is_published else "unpublished"}',
            'is_published': post.is_published
        })