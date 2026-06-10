from django.urls import path
from . import views


app_name = "chat"
urlpatterns = [
    path('', views.UserSearchView.as_view(), name="home"),
    path('<str:username>/', views.ChatroomView.as_view(), name="chatroom"),
    path("chat/groups/", views.GroupSearchView.as_view(), name="group-search"),
    path("chat/<int:group_id>/<slug:group_slug>/", views.GroupRoomView.as_view(), name="grouproom"),
    path("chat/groups/new/", views.CreateGroupView.as_view(), name="create-group"),
    path("chat/groups/all/", views.GroupListView.as_view(), name="group-list"),
]
