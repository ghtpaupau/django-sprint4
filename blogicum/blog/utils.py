from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone

from core.constants import POSTS_BY_PAGE
from .models import Post


def published_condition():
    return Q(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now(),
    )


def posts_with_related():
    return Post.objects.select_related(
        'author', 'category', 'location'
    ).annotate(comment_count=Count('comments')).order_by('-pub_date')


def visible_post(request, post_id):
    condition = published_condition()
    if request.user.is_authenticated:
        condition |= Q(author=request.user)
    return get_object_or_404(
        posts_with_related().filter(condition), pk=post_id
    )


def paginate_posts(request, posts):
    paginator = Paginator(posts, POSTS_BY_PAGE)
    return paginator.get_page(request.GET.get('page'))
