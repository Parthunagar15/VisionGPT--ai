import email

import requests
import json
import os
import base64
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from .models import UserProfile, GeneratedImage
from django.core.files.base import ContentFile
import uuid
# from google import genai
import time
# existing imports...
from .models import UserProfile, GeneratedImage, Transaction  

from django.core.mail import send_mail


def home(request):
    return render(request, 'visiongpt_app/index.html')



def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'visiongpt_app/login.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if password != password2:
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            subject = 'Welcome to VisionGPT! '
            message = f'Hi {username},\n\nWelcome to VisionGPT! Your account is ready and 5 free credits have been added.\n\nStart turning your text into stunning visuals today.\n\nBest,\nThe VisionGPT Team'
            try:
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=True)
            except Exception as e:
                print(f"Email failed to send: {e}")
            messages.success(request, 'Account created! You have 5 free credits.')
            return redirect('home')
    return render(request, 'visiongpt_app/register.html')
    


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def generate_image(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            prompt = data.get('prompt', '').strip()
            ai_model = data.get('ai_model', 'clipdrop') 
        except Exception:
            prompt = request.POST.get('prompt', '').strip()
            ai_model = request.POST.get('ai_model', 'clipdrop')

        if not prompt:
            return JsonResponse({'error': 'Prompt is required.'}, status=400)

        profile = request.user.profile
        if profile.credits <= 0:
            return JsonResponse({'error': 'No credits left. Please upgrade your plan.'}, status=403)

        response_content = None # Binary image data store karne ke liye

        try:
            # ======= 1. CLIPDROP AI LOGIC =======
            if ai_model == 'clipdrop':
                api_key = settings.CLIPDROP_API_KEY
                response = requests.post(
                    'https://clipdrop-api.co/text-to-image/v1',
                    files={'prompt': (None, prompt, 'text/plain')},
                    headers={'x-api-key': api_key},
                    timeout=30
                )
                if response.status_code == 200:
                    response_content = response.content
                else:
                    return JsonResponse({'error': 'ClipDrop API error'}, status=500)

            
           # ======= 2. POLLINATIONS AI LOGIC (Guaranteed Free & Fast) =======
            elif ai_model == 'dalle3':
                import urllib.parse
                
                # Prompt ko URL-safe format mein convert karte hain
                encoded_prompt = urllib.parse.quote(prompt)
                
                # Ek random seed add karte hain taaki har baar unique image aaye
                random_seed = uuid.uuid4().hex[:6]
                
                # Pollinations AI direct GET request accept karta hai, no API key needed!
                API_URL = f"https://image.pollinations.ai/prompt/{encoded_prompt}?seed={random_seed}&width=1024&height=1024&nologo=True"
                
                try:
                    # Yahan requests.get use hoga (POST nahi)
                    response = requests.get(API_URL, timeout=60)
                    
                    if response.status_code == 200:
                        response_content = response.content
                    else:
                        print(f"Pollinations Error: {response.status_code}")
                        return JsonResponse({'error': 'Free AI server is busy. Try again in a moment.'}, status=500)
                        
                except requests.exceptions.Timeout:
                    return JsonResponse({'error': 'AI generation timed out. Please try again.'}, status=500)
                    
            # ======= 3. STABLE DIFFUSION LOGIC =======
            elif ai_model == 'stablediffusion':
                # Apna
                STABILITY_API_KEY = settings.STABILITY_API_KEY #  <-- API KEY 
                
                if not STABILITY_API_KEY or STABILITY_API_KEY == "settings.STABILITY_API_KEY":
                     return JsonResponse({'error': 'Stability API Key missing.'}, status=400)

                # SDXL (Stable Diffusion XL) API endpoint
                api_host = "https://api.stability.ai"
                engine_id = "stable-diffusion-xl-1024-v1-0" 
                
                headers = {
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "Authorization": f"Bearer {STABILITY_API_KEY}"
                }

                payload = {
                    "text_prompts": [
                        {
                            "text": prompt,
                            "weight": 1
                        }
                    ],
                    "cfg_scale": 7,
                    "height": 1024,
                    "width": 1024,
                    "samples": 1,
                    "steps": 30,
                }

                try:
                    response = requests.post(
                        f"{api_host}/v1/generation/{engine_id}/text-to-image",
                        headers=headers,
                        json=payload,
                        timeout=40
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        # Stability AI base64 string return karta hai JSON ke andar
                        if "artifacts" in data and len(data["artifacts"]) > 0:
                            
                            base64_img_str = data["artifacts"][0]["base64"]
                            response_content = base64.b64decode(base64_img_str)
                        else:
                            return JsonResponse({'error': 'No image generated by Stable Diffusion'}, status=500)
                    else:
                        # Handle API errors
                        err_msg = response.json().get('message', 'Stability API Error')
                        return JsonResponse({'error': err_msg}, status=response.status_code)
                        
                except requests.exceptions.Timeout:
                     return JsonResponse({'error': 'Stable Diffusion API timeout'}, status=500)
                except Exception as e:
                     return JsonResponse({'error': f'Stable Diffusion error: {str(e)}'}, status=500)


           
            if response_content:
                image_data = base64.b64encode(response_content).decode('utf-8')
                image_src = f"data:image/png;base64,{image_data}"

                profile.credits -= 1
                profile.save()

                img_record = GeneratedImage(
                    user=request.user,
                    prompt=prompt,
                )
                
                filename = f"gen_{uuid.uuid4().hex[:10]}.png"
                img_record.image.save(filename, ContentFile(response_content))

                return JsonResponse({
                    'success': True,
                    'image': image_src,
                    'credits_left': profile.credits,
                    'id': img_record.id,
                })

        except requests.exceptions.Timeout:
            return JsonResponse({'error': 'Request timed out. Please try again.'}, status=500)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request method.'}, status=405)



@login_required
def dashboard(request):
    images = GeneratedImage.objects.filter(user=request.user)[:20]
    return render(request, 'visiongpt_app/dashboard.html', {
        'images': images,
        'profile': request.user.profile,
    })

def pricing(request):
    plans = [
        {
            'name': 'Free',
            'slug': 'free',
            'price': 0,
            'credits': 5,
            'features': ['5 image generations', 'Basic resolution', 'Community support', 'Watermark on images'],
            'cta': 'Get Started Free',
        },
        {
            'name': 'Basic',
            'slug': 'basic',
            'price': 100,  # Price changed to 100
            'credits': 100,
            # Features updated as per your requirement
            'features': ['100 image generations', 'HD resolution', 'No watermark'], 
            'cta': 'Buy Basic',
            'popular': False,
        },
        {
            'name': 'Advanced',
            'slug': 'advanced',
            'price': 500,  # Price changed to 500
            'credits': 500,
            'features': ['500 image generations', 'HD resolution', 'No watermark'],
            'cta': 'Buy Advanced',
            'popular': True,
        },
        {
            'name': 'Business',
            'slug': 'business',
            'price': 1500, # Updated to INR estimate for consistency
            'credits': 2500,
            'features': ['2500 image generations', 'HD resolution', 'No watermark'],
            'cta': 'Buy Business',
            'popular': False,
        },
    ]
    return render(request, 'visiongpt_app/pricing.html', {'plans': plans})


@login_required
def buy_credits(request, plan_slug):
    """Simulate credit purchase (integrate Stripe/Razorpay in production)."""
    
    # Update this map so the Transaction table gets the correct Rupee amount
    plan_details = {
        'basic': {'credits': 100, 'price': 100.00},
        'advanced': {'credits': 500, 'price': 500.00},
        'business': {'credits': 2500, 'price': 1500.00},
    }
    
    if plan_slug in plan_details:
        details = plan_details[plan_slug]
        
        # 1. Update User Profile
        profile = request.user.profile
        profile.credits += details['credits']
        profile.plan = plan_slug
        profile.save()
        
        # 2. Create Transaction Record
        Transaction.objects.create(
            user=request.user,
            plan=plan_slug.capitalize(),
            amount=details['price'],
            credits=details['credits'],
            payment_status=True 
        )
        subject = 'Credits Added - VisionGPT ✦'
        message = f"Hi {request.user.username},\n\nYour purchase of {details['credits']} credits for the {plan_slug.capitalize()} plan was successful.\n\nYour new balance is {profile.credits} credits.\n\nBest,\nThe VisionGPT Team"
        try:
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [request.user.email], fail_silently=True)
        except Exception as e:
            print(f"Email failed to send: {e}")
        
        messages.success(request, f"Credits added! You now have {profile.credits} credits.")
    else:
        messages.error(request, "Invalid plan selected.")
        
    return redirect('pricing')




import random

def request_login_otp(request):
    if request.user.is_authenticated:
        return redirect('home')
        
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(email=email)
            # 6 digit ka random OTP generate karein
            otp = str(random.randint(100000, 999999))
            
            # Session me OTP aur User ID save karein taaki verify karte waqt kaam aaye
            request.session['login_otp'] = otp
            request.session['login_user_id'] = user.id
            
            # OTP Email bhejein
            subject = 'Your VisionGPT Login OTP ✦'
            message = f'Hi {user.username},\n\nYour one-time password (OTP) for login is: {otp}\n\nDo not share this code with anyone.\n\nBest,\nVisionGPT Team'
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=False)
            
            messages.success(request, 'OTP sent to your email!')
            return redirect('verify_login_otp')
            
        except User.DoesNotExist:
            messages.error(request, "No account found with this email.")
            
    return render(request, 'visiongpt_app/request_otp.html')

def verify_login_otp(request):
    if request.method == 'POST':
        entered_otp = request.POST.get('otp')
        saved_otp = request.session.get('login_otp')
        user_id = request.session.get('login_user_id')
        
        if entered_otp and entered_otp == saved_otp and user_id:
            user = User.objects.get(id=user_id)
            login(request, user)
            
            # Login hone ke baad session se OTP hata dein (Security reason)
            del request.session['login_otp']
            del request.session['login_user_id']
            
            messages.success(request, 'Logged in successfully via OTP!')
            return redirect('home')
        else:
            messages.error(request, "Invalid or expired OTP. Please try again.")
            
    return render(request, 'visiongpt_app/verify_otp.html')