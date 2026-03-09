from django.urls import path
from . import views

app_name = 'admin_panel'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.admin_login, name='login'),
    path('logout/', views.admin_logout, name='logout'),
    
    # Model Management
    path('products/', views.manage_products, name='products'),
    path('products/add/', views.add_product, name='add_product'),
    path('products/edit/<int:pk>/', views.edit_product, name='edit_product'),
    path('products/delete/<int:pk>/', views.delete_product, name='delete_product'),
    path('products/brand/add/', views.add_brand, name='add_brand'),
    path('products/brand/edit/<int:pk>/', views.edit_brand, name='edit_brand'),
    path('products/brand/delete/<int:pk>/', views.delete_brand, name='delete_brand'),
    path('products/service-zones/', views.manage_service_zones, name='service_zones'),
    path('products/service-zones/add/', views.add_service_zone, name='add_service_zone'),
    path('products/service-zones/edit/<int:pk>/', views.edit_service_zone, name='edit_service_zone'),
    path('products/service-zones/delete/<int:pk>/', views.delete_service_zone, name='delete_service_zone'),
    
    path('orders/', views.manage_orders, name='orders'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),
    
    path('users/', views.manage_users, name='users'),
    path('users/<int:pk>/', views.user_detail, name='user_detail'),
    
    # Home Content
    path('home-content/', views.manage_home_content, name='home_content'),
    path('home-content/notification-banner/add/', views.add_notification_banner, name='add_notification_banner'),
    path('home-content/notification-banner/edit/<int:pk>/', views.edit_notification_banner, name='edit_notification_banner'),
    path('home-content/notification-banner/delete/<int:pk>/', views.delete_notification_banner, name='delete_notification_banner'),
    path('home-content/main-slider/edit/<int:pk>/', views.edit_main_slider, name='edit_main_slider'),
    path('home-content/slider-image/add/', views.add_slider_image, name='add_slider_image'),
    path('home-content/slider-image/edit/<int:pk>/', views.edit_slider_image, name='edit_slider_image'),
    path('home-content/slider-image/delete/<int:pk>/', views.delete_slider_image, name='delete_slider_image'),
    path('home-content/hot-sales/add/', views.add_hot_sales_product, name='add_hot_sales_product'),
    path('home-content/hot-sales/edit/<int:pk>/', views.edit_hot_sales_product, name='edit_hot_sales_product'),
    path('home-content/hot-sales/delete/<int:pk>/', views.delete_hot_sales_product, name='delete_hot_sales_product'),
    path('home-content/service-van/add/', views.add_service_van_image, name='add_service_van_image'),
    path('home-content/service-van/edit/<int:pk>/', views.edit_service_van_image, name='edit_service_van_image'),
    path('home-content/service-van/delete/<int:pk>/', views.delete_service_van_image, name='delete_service_van_image'),
    path('home-content/tyre-pattern/add/', views.add_tyre_pattern, name='add_tyre_pattern'),
    path('home-content/tyre-pattern/edit/<int:pk>/', views.edit_tyre_pattern, name='edit_tyre_pattern'),
    path('home-content/tyre-pattern/delete/<int:pk>/', views.delete_tyre_pattern, name='delete_tyre_pattern'),
    path('home-content/customer-review-image/add/', views.add_customer_review_image, name='add_customer_review_image'),
    path('home-content/customer-review-image/edit/<int:pk>/', views.edit_customer_review_image, name='edit_customer_review_image'),
    path('home-content/customer-review-image/delete/<int:pk>/', views.delete_customer_review_image, name='delete_customer_review_image'),
    
    # Dealers
    path('dealers/', views.manage_dealers, name='dealers'),
    path('dealers/geocode/', views.geocode_search, name='geocode_search'),
    path('dealers/add/', views.add_dealer, name='add_dealer'),
    path('dealers/edit/<int:pk>/', views.edit_dealer, name='edit_dealer'),
    path('dealers/delete/<int:pk>/', views.delete_dealer, name='delete_dealer'),
    
    # Reviews
    path('reviews/', views.manage_reviews, name='reviews'),
    path('reviews/add/', views.add_review, name='add_review'),
    path('reviews/edit/<int:pk>/', views.edit_review, name='edit_review'),
    path('reviews/delete/<int:pk>/', views.delete_review, name='delete_review'),
    
    # News Events
    path('news-events/', views.manage_news_events, name='news_events'),
    path('news-events/add/', views.add_news_event, name='add_news_event'),
    path('news-events/edit/<int:pk>/', views.edit_news_event, name='edit_news_event'),
    path('news-events/delete/<int:pk>/', views.delete_news_event, name='delete_news_event'),
    
    # About
    path('about/', views.manage_about, name='about'),
    path('about/ceo-vision/add/', views.add_ceo_vision, name='add_ceo_vision'),
    path('about/ceo-vision/edit/<int:pk>/', views.edit_ceo_vision, name='edit_ceo_vision'),
    path('about/ceo-vision/delete/<int:pk>/', views.delete_ceo_vision, name='delete_ceo_vision'),
    path('about/team-member/add/', views.add_team_member, name='add_team_member'),
    path('about/team-member/edit/<int:pk>/', views.edit_team_member, name='edit_team_member'),
    path('about/team-member/delete/<int:pk>/', views.delete_team_member, name='delete_team_member'),
    path('about/welfare-association/add/', views.add_welfare_association, name='add_welfare_association'),
    path('about/welfare-association/edit/<int:pk>/', views.edit_welfare_association, name='edit_welfare_association'),
    path('about/welfare-association/delete/<int:pk>/', views.delete_welfare_association, name='delete_welfare_association'),
    
    # Services
    path('services/', views.manage_services, name='services'),
    path('services/add/', views.add_service, name='add_service'),
    path('services/edit/<int:pk>/', views.edit_service, name='edit_service'),
    path('services/delete/<int:pk>/', views.delete_service, name='delete_service'),
    
    # Careers
    path('careers/', views.manage_careers, name='careers'),
    path('careers/job/add/', views.add_job, name='add_job'),
    path('careers/job/edit/<int:pk>/', views.edit_job, name='edit_job'),
    path('careers/job/delete/<int:pk>/', views.delete_job, name='delete_job'),
    
    # Contact
    path('contact/', views.manage_contact, name='contact'),
    path('contact/info/', views.edit_contact_info, name='contact_info'),
    path('footer/', views.edit_footer_info, name='footer_info'),
    path('settings/google-oauth/', views.edit_google_oauth, name='google_oauth'),
    path('contact/<int:pk>/', views.contact_detail, name='contact_detail'),
    path('contact/delete/<int:pk>/', views.delete_contact, name='delete_contact'),
    
    # History
    path('history/', views.manage_history, name='history'),
    path('history/add/', views.add_history_milestone, name='add_history_milestone'),
    path('history/edit/<int:pk>/', views.edit_history_milestone, name='edit_history_milestone'),
    path('history/delete/<int:pk>/', views.delete_history_milestone, name='delete_history_milestone'),
]

