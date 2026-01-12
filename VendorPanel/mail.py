import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import pandas as pd

def sendmailofVendor(email_to='', Store_Name='', storeaddress=''):
    """
    Send email notification for a new store.

    :param email_to: Email address to send to.
    :param Store_Name: Name of the store.
    :param storeaddress: Address of the new store.
    """
    email_from = 'info@weedx.io'
    password = 'rendkxhuhxmldnmv'
    date_str = pd.Timestamp.today().strftime('%Y-%m-%d')

    email_message = MIMEMultipart()
    email_message['From'] = email_from
    email_message['To'] = email_to
    email_message['Subject'] = f'New Store Added - {Store_Name} Details - {date_str}'

    # Attach the email content
    email_content = f'''
  <!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome Email</title>
  
</head>
<body style=" font-family: Arial, sans-serif;
margin: 0;
padding: 0;
background-color: #f5f5f5;
color: #333;">
    <div style="max-width: 600px; margin: 20px auto; background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);">
        <div style="  padding: 20px;
        text-align: center;
        color: white;">
            <img style=" max-width: 100px;  margin-bottom: 10px;" 
            src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabazelogo.png" 
            alt="Cannabaze Logo">
            <!-- <h2>POS SYSTEM</h2> -->
        </div>
        <div class="banner">
            <!-- <h2>POS SYSTEM</h2> -->
            <img  style=" width: 100%;"
             src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabaze_copy2.png" 
            alt="Cannabaze Logo">
        </div>
     
        <!-- Content -->
        <div style="padding: 20px;">
            <h1 style="font-size: 20px; color: #66bb6a; text-align: center; margin-bottom: 10px;">Welcome to Cannabaze!</h1>
            <h4 style="font-size: 16px; color: #444444; text-align: center; margin-bottom: 40px;">We&#39;re excited to help you grow your cannabis business.</h4>
            <p style="line-height: 1.6; margin: 10px 0;">Dear Vendor,</p>
            <p style="line-height: 1.6; margin: 10px 0;">
                Thank you for adding your store, {Store_Name}, to Cannabaze! We&#39;re thrilled to have you on board.
            </p>
            <h3 style="line-height: 1.6; margin: 10px 0;">What Happens Next?</h3>
            <p style="line-height: 1.6; margin: 10px 0;"><strong>Store Review:</strong> Our team is currently reviewing the details you&#39;ve submitted. Once everything is approved, your store will be live on Weedclik, where customers can browse your menu and place orders for delivery or pickup.</p>
            <p style="line-height: 1.6; margin: 10px 0;"><strong>Approval Process:</strong> After approval, you&#39;ll be able to manage your store, inventory, and menu through Cannabaze.</p>
            <p style="line-height: 1.6; margin: 10px 0;">
                While we review your submission, if you have any questions or need assistance, please don&#39;t hesitate to contact our support team.
            </p>
            <div>
                <p style="line-height: 1.6; margin: 10px 0;"><b>Need Help?</b></p>
                <p style="line-height: 1.6; margin: 10px 0;">Our support team is here to assist you every step of the way.</p>
                <p style="margin-bottom: 10px;"><b>Email us:</b>  <a href="mailto:info@weedx.io"><img style="width: 30px; height: 30px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/email.png" alt="email"/></a></p>
                <p><b>WhatsApp us for instant support:</b> <a href="https://api.whatsapp.com/send?phone=15303858664"><img style="width: 30px; height: 30px;" src="" alt="whatsapp"/></a></p>
            </div>
            <div>
                <p style="line-height: 1.6; margin: 10px 0;"><b>Manage Your Business</b></p>
                <p style="line-height: 1.6; margin: 10px 0;">Use the Cannabaze App to manage your inventory, track orders, and streamline your operations.</p>
                <div style="display: flex; gap: 10px; align-items: center; justify-content: center;">
                 <a href="mailto:info@weedx.io"><img style="width: 30px; height: 30px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/andriod1.png" alt="android"/></a>
                 <a href="https://api.whatsapp.com/send?phone=15303858664"><img style="width: 30px; height: 30px;" src="https://www.gstatic.com/social/photosui/images/appstore_badge_135x40dp_1x.png" alt="Apple"/></a>
                </div>
            </div>
        </div>
    
        <!-- Footer -->
        <div style="background-color: #f5f5f5; padding: 20px; text-align: center; font-size: 15px; color: #888;">
            <p style="line-height: 1.6; margin: 10px 0;">Connect With Us</p>
                    <a href="https://www.facebook.com/people/Weedxio/61550742531174/"><img style=" max-width: 40px; margin: 0 5px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/facebook_1.png" alt="Facebook"/></a>
                    <a href="https://x.com/i/flow/login?redirect_after_login=%2FWeedx_io"><img style=" max-width: 40px; margin: 0 5px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/twitter_1_1.png" alt="Twitter"/></a>
                    <a href="https://www.linkedin.com/company/weedx-io/"><img style=" max-width: 40px; margin: 0 5px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/linkedin.png" alt="WhatsApp"/></a>
                    <a href="https://www.instagram.com/weedx_io/"><img style="max-width: 40px; margin: 0 5px;" src="https://i.ibb.co/WyL3JHL/307780-P800-TO-176.jpg" alt="WhatsApp"/></a>
                 
            <div style="display: flex; justify-content: center; align-items: center; gap: 30px;">
                  <a href="#"><img style=" width: 80px;
                    max-width: 120px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabis_icon_1.png" alt="WhatsApp"></a>
         
                <p style="text-align: start; font-size: 14px; font-weight: 500; line-height: 1.5;">
                    <b> CANNABAZE</b><br>
                    <b> Address</b> : United States, Canada<br>
                    <b> Mobile No.</b> : +1 (209) 655-0360<br>
                    <b> Email </b>: info@weedx.io<br>
                </p>
            </div>
        </div>
    </div>
</body>
</html>
    '''
    email_message.attach(MIMEText(email_content, "html"))

    # Send the email
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(email_from, password)
        server.sendmail(email_from, email_to, email_message.as_string())

def sendmailofAdmin(email_to='', Store_Name='', storeaddress=''):
    """
    Send email notification for a new store.

    :param email_to: Email address to send to.
    :param Store_Name: Name of the store.
    :param storeaddress: Address of the new store.
    """
    email_from = 'info@weedx.io'
    password = 'rendkxhuhxmldnmv'
    date_str = pd.Timestamp.today().strftime('%Y-%m-%d')

    email_message = MIMEMultipart()
    email_message['From'] = email_from
    email_message['To'] = email_to
    email_message['Subject'] = f'New Store Added - [{Store_Name}] Details - {date_str}'

    # Attach the email content
    email_content = f'''

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome Email</title>

</head>
<body>
    <body style=" font-family: Arial, sans-serif;
    margin: 0;
    padding: 0;
    background-color: #f5f5f5;
    color: #333;">
        <div style="max-width: 600px; margin: 20px auto; background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);">
            <div style="  padding: 20px;
            text-align: center;
            color: white;">
                <img style=" max-width: 100px;  margin-bottom: 10px;" 
                src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabazelogo.png" 
                alt="Cannabaze Logo"/>
                <!-- <h2>POS SYSTEM</h2> -->
            </div>
            <div class="banner">
                <!-- <h2>POS SYSTEM</h2> -->
                <img  style=" width: 100%;"
                 src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabaze_copy2.png" 
                alt="Cannabaze Logo"/>
            </div>
         
            <!-- Content -->
            <div style="padding: 20px;">
                <h1 style="font-size: 20px; color: #66bb6a; text-align: center; margin-bottom: 10px;">Welcome to Cannabaze!</h1>
                <h4 style="font-size: 16px; color: #444444; text-align: center; margin-bottom: 40px;">We&#39;re excited to help you grow your cannabis business.</h4>
                <p style="line-height: 1.6; margin: 10px 0;">Dear [Admin Name],</p>
                <p style="line-height: 1.6; margin: 10px 0;">
                    A new store has been added to Cannabaze by a {Store_Name}. The store is now pending review and approval before it can go live on WeedX.io.
                </p>

                 <div style=" margin: 30px 0;">
                <p style="  margin-bottom: 0;
                margin:  0;
               font-size: 14px;
               font-weight: 500;
               line-height: 1.5;"><strong>Store Details:</strong> </p>
                <p style="  margin-bottom: 0;
                margin:  0;
               font-size: 14px;
               font-weight: 500;
               line-height: 1.5;"><strong>Store Name:</strong> {Store_Name}</p>
                <p style="  margin-bottom: 0;
                margin:  0;
               font-size: 14px;
               font-weight: 500;
               line-height: 1.5;"><strong>Vendor Name:</strong></p>
                <p style="  margin-bottom: 0;
                margin:  0;
               font-size: 14px;
               font-weight: 500;
               line-height: 1.5;"><strong>Store Location:</strong> {storeaddress}</p>
                <p style="  margin-bottom: 0;
                margin:  0;
               font-size: 14px;
               font-weight: 500;
               line-height: 1.5;"><strong>Submitted On:</strong> 12-12-24 | 5 : 45 PM </p>
                </div>  
                <h3>What You Need to Do:</h3>
                <p>Review the vendor’s details and approve their store for display on WeedX.io.
                    Ensure the store’s menu, inventory, and other information are correct before activation.</p>  
                <div>
                    <p style="line-height: 1.6; margin: 10px 0;"><b>Need Help?</b></p>
                    <p style="line-height: 1.6; margin: 10px 0;">Our support team is here to assist you every step of the way.</p>
                    <p style="margin-bottom: 10px;"><b>Email us:</b>  <a href="mailto:info@weedx.io"><img style="width: 30px; height: 30px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/email.png" alt="email"/></a></p>
                    <p><b>WhatsApp us for instant support:</b> <a href="https://api.whatsapp.com/send?phone=15303858664"><img style="width: 30px; height: 30px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/whatsapp_1.png" alt="whatsapp"/></a></p>
                </div>
                <div>
                    <p style="line-height: 1.6; margin: 10px 0;"><b>Manage Your Business</b></p>
                    <p style="line-height: 1.6; margin: 10px 0;">Use the Cannabaze App to manage your inventory, track orders, and streamline your operations.</p>
                     <div style="display: flex; gap: 10px; align-items: center; justify-content: center;">
                     <a href="https://play.google.com/store/apps/details?id=com.cannabaze&pcampaignid=web_share"><img style="width: 80px; height: 30px;" src="https://www.gstatic.com/social/photosui/images/google_play_badge_135x40dp_1x.png" alt="android"/></a>
                     <a href="https://apps.apple.com/in/app/cannabaze-cannabis-pos/id6504928507"><img style="width: 80px; height: 30px;" src="https://www.gstatic.com/social/photosui/images/appstore_badge_135x40dp_1x.png" alt="Apple"/></a>
                    </div>
                </div>
            </div>
        
            <!-- Footer -->
            <div style="background-color: #f5f5f5; padding: 20px; text-align: center; font-size: 15px; color: #888;">
                <p style="line-height: 1.6; margin: 10px 0;">Connect With Us</p>
                    <a href="https://www.facebook.com/people/Weedxio/61550742531174/"><img style=" max-width: 40px; margin: 0 5px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/facebook_1.png" alt="Facebook"/></a>
                    <a href="https://x.com/i/flow/login?redirect_after_login=%2FWeedx_io"><img style=" max-width: 40px; margin: 0 5px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/twitter_1_1.png" alt="Twitter"/></a>
                    <a href="https://www.linkedin.com/company/weedx-io/"><img style=" max-width: 40px; margin: 0 5px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/linkedin.png" alt="WhatsApp"/></a>
                    <a href="https://www.instagram.com/weedx_io/"><img style="max-width: 40px; margin: 0 5px;" src="https://i.ibb.co/WyL3JHL/307780-P800-TO-176.jpg" alt="WhatsApp"/></a>
                   <div style="display: flex; justify-content: center; align-items: center; gap: 30px;">
                      <a href="#"><img style=" width: 80px; max-width: 120px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabis_icon_1.png" alt="WhatsApp"/></a>
             
                    <p style="text-align: start; font-size: 14px; font-weight: 500; line-height: 1.5;">
                        <b> CANNABAZE</b><br>
                        <b> Address</b> : United States, Canada<br>
                        <b> Mobile No.</b> : +1 (209) 655-0360<br>
                        <b> Email </b>: info@weedx.io<br>
                    </p>
                </div>
            </div>
        </div>
    </body>
</body>
</html>
    '''
    email_message.attach(MIMEText(email_content, "html"))

    # Send the email
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(email_from, password)
        server.sendmail(email_from, email_to, email_message.as_string())

def sendmailofAdminaftervenderregister(email_to='', username=''):
    """
    Send email notification for a new store.

    :param email_to: Email address to send to.
    :param Store_Name: Name of the store.
    :param storeaddress: Address of the new store.
    """
    email_from = 'info@weedx.io'
    password = 'rendkxhuhxmldnmv'
    date_str = pd.Timestamp.today().strftime('%Y-%m-%d')

    email_message = MIMEMultipart()
    email_message['From'] = email_from
    email_message['To'] = email_to
    email_message['Subject'] = f'New Vendor Registration Alert: [{username}]'

    # Attach the email content
    email_content = f'''
   <!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome Email</title>

</head>

<body style=" font-family: Arial, sans-serif;
    margin: 0;
    padding: 0;
    background-color: #f5f5f5;
    color: #333;">
    <div
        style="max-width: 600px; margin: 20px auto; background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);">
        <div style="  padding: 20px;
            text-align: center;
            color: white;">
            <img style=" max-width: 100px;  margin-bottom: 10px;"
                src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabazelogo.png" alt="Cannabaze Logo" />
            <!-- <h2>POS SYSTEM</h2> -->
        </div>
        <div class="banner">
            <!-- <h2>POS SYSTEM</h2> -->
            <img style=" width: 100%;" src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabaze_copy2.png"
                alt="Cannabaze Logo" />
        </div>

        <!-- Content -->
        <div style="padding: 20px;">
            <h1 style="font-size: 20px; color: #66bb6a; text-align: center; margin-bottom: 10px;">Welcome to Cannabaze!
            </h1>
            <h4 style="font-size: 16px; color: #444444; text-align: center; margin-bottom: 40px;">We&#39;re excited to
                help you grow your cannabis business.</h4>
            <p style="line-height: 1.6; margin: 10px 0;">Dear Admin ,</p>
            <p style="line-height: 1.6; margin: 10px 0;">
                We’re excited to inform you that [Vendor Name] has successfully signed up on Cannabaze!
            </p>



            <div style=" margin: 30px 0;">
                <p style="  margin-bottom: 0;
                    margin:  0;
                   font-size: 14px;
                   font-weight: 500;
                   line-height: 1.5;"><strong>Vendor Details:</strong> </p>
                <p style="  margin-bottom: 0;
                    margin:  0;
                   font-size: 14px;
                   font-weight: 500;
                   line-height: 1.5;"><strong>Vendor Name:</strong> {username}</p>
                <p style="  margin-bottom: 0;
                    margin:  0;
                   font-size: 14px;
                   font-weight: 500;
                   line-height: 1.5;"><strong>Email:</strong> {email_to}
                </p>
                <!-- <p style="  margin-bottom: 0;
                     margin:  0;
                    font-size: 14px;
                    font-weight: 500;
                    line-height: 1.5;"><strong>Signup Date: </strong> [Signup Date/Time] </p> -->
            </div>
            <div>
                <p style="line-height: 1.6; margin: 10px 0;"><b>Need Help?</b></p>
                <p style="line-height: 1.6; margin: 10px 0;">Our support team is here to assist you every step of the
                    way.</p>
                <p style="margin-bottom: 10px;"><b>Email us:</b> <a href="mailto:info@weedx.io"><img
                            style="width: 30px; height: 30px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/email.png" alt="email" /></a></p>
                <p><b>WhatsApp us for instant support:</b> <a
                        href="https://api.whatsapp.com/send?phone=15303858664"><img style="width: 30px; height: 30px;"
                            src="https://selnew.s3.amazonaws.com/media/BlankImage/whatsapp_1.png" alt="whatsapp" /></a></p>
            </div>
            <div>
                <p style="line-height: 1.6; margin: 10px 0;"><b>Manage Your Business</b></p>
                <p style="line-height: 1.6; margin: 10px 0;">Use the Cannabaze App to manage your inventory, track
                    orders, and streamline your operations.</p>
                <div style="display: flex; gap: 10px; align-items: center; justify-content: center;">
                    <a href="https://play.google.com/store/apps/details?id=com.cannabaze&pcampaignid=web_share"><img style="width: 100px; height: 40px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/andriod1.png" alt="android" /></a>
                    <a href="https://apps.apple.com/in/app/cannabaze-cannabis-pos/id6504928507"><img style="width: 100px; height: 100px;"
                            src="https://www.gstatic.com/social/photosui/images/appstore_badge_135x40dp_1x.png" alt="Apple" /></a>
                </div>
            </div>
        </div>
        <!-- Footer -->
        <div style="background-color: #f5f5f5; padding: 20px; text-align: center; font-size: 15px; color: #888;">
            <p style="line-height: 1.6; margin: 10px 0;">Connect With Us</p>
            <a href="https://www.facebook.com/people/Weedxio/61550742531174/"><img
                    style=" max-width: 40px; margin: 0 5px;"
                    src="https://selnew.s3.amazonaws.com/media/BlankImage/facebook_1.png" alt="Facebook" /></a>
            <a href="https://x.com/i/flow/login?redirect_after_login=%2FWeedx_io"><img
                    style=" max-width: 40px; margin: 0 5px;"
                    src="https://selnew.s3.amazonaws.com/media/BlankImage/twitter_1_1.png" alt="Twitter" /></a>
            <a href="https://www.linkedin.com/company/weedx-io/"><img style=" 
                    max-width: 40px; margin: 0 5px;"
                    src="https://selnew.s3.amazonaws.com/media/BlankImage/linkedin.png"
                    alt="WhatsApp" /></a>
            <!-- <a href="https://www.instagram.com/weedx_io/"><img style=" 
                    max-width: 40px; margin: 0 5px;"
                    src="https://selnew.s3.amazonaws.com/media/BlankImage/whatsapp_1.png"
                    alt="WhatsApp" /></a> -->

           <section style="width: 100%; padding: 20px; text-align: center;">
                 <table style="width: 100%; margin: 0 auto;">
        <tr>
            <td style="text-align: center; padding-right: 15px;">
                <a href="#">
                    <img style="width: 80px; max-width: 120px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabis_icon_1.png" alt="WhatsApp">
                </a>
            </td>
            <td style="text-align: left;">
                <p style="font-size: 14px; font-weight: 500; line-height: 1.5;">
                    <b>CANNABAZE</b><br>
                    <b>Address</b>: United States, Canada<br>
                    <b>Mobile No.</b>: +1 (209) 655-0360<br>
                    <b>Email</b>: info@weedx.io<br>
                </p>
            </td>
        </tr>
    </table>
</section>
        </div>
    </div>
</body>

</html>
    '''
    email_message.attach(MIMEText(email_content, "html"))

    # Send the email
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(email_from, password)
        server.sendmail(email_from, email_to, email_message.as_string())
        
def sendmailforRegisterwellcomemsg(email_to='', username=''):
    """
    Send email notification for a new store.

    :param email_to: Email address to send to.
    :param Store_Name: Name of the store.
    :param storeaddress: Address of the new store.
    """
    email_from = 'info@weedx.io'
    password = 'rendkxhuhxmldnmv'
    date_str = pd.Timestamp.today().strftime('%Y-%m-%d')

    email_message = MIMEMultipart()
    email_message['From'] = email_from
    email_message['To'] = email_to
    email_message['Subject'] = f'Welcome to Cannabaze – Let’s Get Started! '

    # Attach the email content
    email_content = f'''
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome Email</title>

</head>

<body>

    <body style=" font-family: Arial, sans-serif;
    margin: 0;
    padding: 0;
    background-color: #f5f5f5;
    color: #333;">
        <div
            style="max-width: 600px; margin: 20px auto; background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);">
            <div style="  padding: 20px;
            text-align: center;
            color: white;">
                <img style=" max-width: 100px;  margin-bottom: 10px;"
                    src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabazelogo.png" alt="Cannabaze Logo" />
                <!-- <h2>POS SYSTEM</h2> -->
            </div>
            <div class="banner">
                <!-- <h2>POS SYSTEM</h2> -->
                <img style=" width: 100%;" src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabaze_copy2.png"
                    alt="Cannabaze Logo" />
            </div>

            <!-- Content -->
            <div style="padding: 20px;">
                <h1 style="font-size: 20px; color: #66bb6a; text-align: center; margin-bottom: 10px;">Welcome to
                    Cannabaze!</h1>
                <h4 style="font-size: 16px; color: #444444; text-align: center; margin-bottom: 40px;">We&#39;re excited
                    to help you grow your cannabis business.</h4>
                <p style="line-height: 1.6; margin: 10px 0;">Dear {username} ,</p>
                <p style="line-height: 1.6; margin: 10px 0;">
                    Thank you for signing up for Cannabaze! We're thrilled to have you join our platform, designed to
                    simplify inventory management and connect your store with thousands of potential customers through
                    WeedX.io.
                </p>

                <h3>What’s Next?</h3>
                <p>Add Your Store </p>
                <p>Start by adding your store details, menu, and inventory. Once approved, your store will appear on <a
                        href="https://www.weedx.io/">WeedX.io</a>, enabling customers to browse your offerings and place
                    orders. </p>


                <div style="text-align: center;">
                    <a href="https://cannabaze.com/signup"
                        style="background-color: #31B655; color: #fff; text-decoration: none; border: none; border-radius: 5px; padding: 8px 20px; font-size: 14px; font-weight: 600;">Add
                        Business</a>

                </div>
                <div>
                    <p style="line-height: 1.6; margin: 10px 0;"><b>Need Help?</b></p>
                    <p style="line-height: 1.6; margin: 10px 0;">Our support team is here to assist you every step of
                        the way.</p>
                    <p style="margin-bottom: 10px;"><b>Email us:</b> <a href="mailto:info@weedx.io"><img
                                style="width: 30px; height: 30px;"
                                src="https://selnew.s3.amazonaws.com/media/BlankImage/email.png" alt="email" /></a></p>
                    <p><b>WhatsApp us for instant support:</b> <a
                            href="https://api.whatsapp.com/send?phone=15303858664"><img
                                style="width: 30px; height: 30px;"
                                src="https://selnew.s3.amazonaws.com/media/BlankImage/whatsapp_1.png"
                                alt="whatsapp" /></a></p>
                </div>
               <div>
                        <p><strong>Manage Your Business</strong></p>
                        <p>Use the Cannabaze App to manage your inventory, track orders, and streamline your operations. You can also manage your store via our website: <a href="https://cannabaze.com/login">https://cannabaze.com</a>.</p>
                        <div style="text-align: center;">
                            <a href="https://play.google.com/store/apps/details?id=com.cannabaze&pcampaignid=web_share">
                                <img src="https://www.gstatic.com/social/photosui/images/google_play_badge_135x40dp_1x.png" alt="android" style="width: 80px; height: 30px;"/>
                            </a>
                            <a href="https://apps.apple.com/in/app/cannabaze-cannabis-pos/id6504928507">
                                <img src="https://www.gstatic.com/social/photosui/images/appstore_badge_135x40dp_1x.png" alt="Apple" style="width: 80px; height: 30px;"/>
                            </a>
                        </div>
                    </div>
            </div>

            <!-- Footer -->
            <div style="background-color: #f5f5f5; padding: 20px; text-align: center; font-size: 15px; color: #888;">
                <p style="line-height: 1.6; margin: 10px 0;">Connect With Us</p>
                <a href="https://www.facebook.com/people/Weedxio/61550742531174/"><img
                        style=" max-width: 40px; margin: 0 5px;"
                        src="https://selnew.s3.amazonaws.com/media/BlankImage/facebook_1.png"
                        alt="Facebook" /></a>
                <a href="https://x.com/i/flow/login?redirect_after_login=%2FWeedx_io"><img
                        style=" max-width: 40px; margin: 0 5px;"
                        src="https://selnew.s3.amazonaws.com/media/BlankImage/twitter_1_1.png"
                        alt="Twitter" /></a>
                <a href="https://www.linkedin.com/company/weedx-io/"><img style=" max-width: 40px; margin: 0 5px;"
                        src="https://selnew.s3.amazonaws.com/media/BlankImage/linkedin.png"
                        alt="WhatsApp" /></a>
                <a href="https://www.instagram.com/weedx_io/"><img style="max-width: 40px; margin: 0 5px;"
                        src="https://i.ibb.co/WyL3JHL/307780-P800-TO-176.jpg" alt="WhatsApp" /></a>
                <section style="width: 100%; padding: 20px; text-align: center;">
    <table style="width: 100%; margin: 0 auto;">
        <tr>
            <td style="text-align: center; padding-right: 15px;">
                <a href="#">
                    <img style="width: 80px; max-width: 120px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabis_icon_1.png" alt="WhatsApp">
                </a>
            </td>
            <td style="text-align: left;">
                <p style="font-size: 14px; font-weight: 500; line-height: 1.5;">
                    <b>CANNABAZE</b><br>
                    <b>Address</b>: United States, Canada<br>
                    <b>Mobile No.</b>: +1 (209) 655-0360<br>
                    <b>Email</b>: info@weedx.io<br>
                </p>
            </td>
        </tr>
    </table>
</section>
            </div>
        </div>
    </body>
</body>

</html>
    '''
    email_message.attach(MIMEText(email_content, "html"))

    # Send the email
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(email_from, password)
        server.sendmail(email_from, email_to, email_message.as_string())

def send_mail_for_store_update( store, original_status, updated_status):
        """
        Function to send an email notification when the Status field is updated.
        """
        subject = f"Status Update for Store: {store.Store_Name}"
        message = (
            f"Dear User,\n\n"
            f"The status for the store '{store.Store_Name}' has been updated.\n\n"
            f"Previous Status: {original_status}\n"
            f"Updated Status: {updated_status}\n\n"
            f"Best regards,\n"
            f"Your Team"
        )
        recipient_list = ['admin@example.com']  # Replace with the desired recipient(s)
        sender_email = 'no-reply@example.com'  # Replace with your sender email
        
        # Sending the email
        send_mail(subject, message, sender_email, recipient_list)

def send_mail_for_store_update_Active(email_to='', Store_Name='' , Vonder_name = ""):
    """
    Send email notification for a new store.

    :param email_to: Email address to send to.
    :param Store_Name: Name of the store.
    :param storeaddress: Address of the new store.
    """
    email_from = 'info@weedx.io'
    password = 'rendkxhuhxmldnmv'
    # date_str = pd.Timestamp.today().strftime('%Y-%m-%d')

    email_message = MIMEMultipart()
    email_message['From'] = email_from
    email_message['To'] = email_to
    email_message['Subject'] = f'Welcome to Cannabaze – Let’s Get Started! '

    # Attach the email content
    email_content = f'''
    
<!DOCTYPE html>
<html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Welcome Email</title>
    
    </head>
    <body style=" font-family: Arial, sans-serif;
    margin: 0;
    padding: 0;
    background-color: #f5f5f5;
    color: #333;">
        <div style="max-width: 600px; margin: 20px auto; background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);">
            <div style="  padding: 20px;
            text-align: center;
            color: white;">
                <img style=" max-width: 100px;  margin-bottom: 10px;" 
                 src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabazelogo.png"
                alt="Cannabaze Logo">
                <!-- <h2>POS SYSTEM</h2> -->
            </div>
            <div class="banner">
                <!-- <h2>POS SYSTEM</h2> -->
                <img  style=" width: 100%;"
                 src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabaze_copy2.png" 
                alt="Cannabaze Logo">
            </div>
         
            <!-- Content -->
            <div style="padding: 20px;">
                <h1 style="font-size: 20px; color: #66bb6a; text-align: center; margin-bottom: 10px;">Welcome to Cannabaze!</h1>
                <h4 style="font-size: 16px; color: #444444; text-align: center; margin-bottom: 40px;">We&#39;re excited to help you grow your cannabis business.</h4>
                <p style="line-height: 1.6; margin: 10px 0;">Dear {Vonder_name}</p>
                <p style="line-height: 1.6; margin: 10px 0;">
                    Congratulations! Your store, {Store_Name}, has been successfully approved and is now live on WeedX.io. Customers can now browse your menu and place orders for delivery or pickup.
                </p>
                <h3 style="line-height: 1.6; margin: 10px 0;">Manage Your Entire Store Listing</h3>
                <p style="line-height: 1.6; margin: 10px 0;">You can easily manage your store’s menu, inventory, and details directly from Cannabaze, either through our web platform or our mobile app. Stay connected and keep everything up-to-date on the go!
                </p>
                <div>
                    <p style="line-height: 1.6; margin: 10px 0;"><b>Need Help?</b></p>
                    <p style="line-height: 1.6; margin: 10px 0;">Our support team is here to assist you every step of the way.</p>
                    <p style="margin-bottom: 10px; display: flex; align-items: center;"><b>Email us:</b>  <a href="mailto:info@weedx.io"><img style="width: 30px; height: 30px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/email.png" alt="email"/></a></p>
                    <p style="display: flex; align-items: center;"><b>WhatsApp us for instant support:</b> <a href="https://api.whatsapp.com/send?phone=15303858664"><img style="width: 30px; height: 30px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/whatsapp_1.png" alt="whatsapp"/></a></p>
                </div>
                <div>
                        <p><strong>Manage Your Business</strong></p>
                        <p>Use the Cannabaze App to manage your inventory, track orders, and streamline your operations. You can also manage your store via our website: <a href="https://cannabaze.com/login">https://cannabaze.com</a>.</p>
                        <div style="text-align: center;">
                            <a href="https://play.google.com/store/apps/details?id=com.cannabaze&pcampaignid=web_share">
                                <img src="https://www.gstatic.com/social/photosui/images/google_play_badge_135x40dp_1x.png" alt="android" style="width: 80px; height: 30px;"/>
                            </a>
                            <a href="https://apps.apple.com/in/app/cannabaze-cannabis-pos/id6504928507">
                                <img src="https://www.gstatic.com/social/photosui/images/appstore_badge_135x40dp_1x.png" alt="Apple" style="width: 80px; height: 30px;"/>
                            </a>
                        </div>
                    </div>
            </div>
        
            <!-- Footer -->
            <div style="background-color: #f5f5f5; padding: 20px; text-align: center; font-size: 15px; color: #888;">
                <p style="line-height: 1.6; margin: 10px 0;">Connect With Us</p>
                     <a href="https://www.facebook.com/people/Weedxio/61550742531174/"><img style=" max-width: 40px; margin: 0 5px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/facebook_1.png" alt="Facebook"/></a>
                    <a href="https://x.com/i/flow/login?redirect_after_login=%2FWeedx_io"><img style=" max-width: 40px; margin: 0 5px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/twitter_1_1.png" alt="Twitter"/></a>
                    <a href="https://www.linkedin.com/company/weedx-io/"><img style=" max-width: 40px; margin: 0 5px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/linkedin.png" alt="WhatsApp"/></a>
                    <a href="https://www.instagram.com/weedx_io/"><img style="max-width: 40px; margin: 0 5px;" src="https://i.ibb.co/WyL3JHL/307780-P800-TO-176.jpg" alt="WhatsApp"/></a>
                 
                 <section style="width: 100%; padding: 20px; text-align: center;">
    <table style="width: 100%; margin: 0 auto;">
        <tr>
            <td style="text-align: center; padding-right: 15px;">
                <a href="#">
                    <img style="width: 80px; max-width: 120px;" src="https://selnew.s3.amazonaws.com/media/BlankImage/cannabis_icon_1.png" alt="WhatsApp">
                </a>
            </td>
            <td style="text-align: left;">
                <p style="font-size: 14px; font-weight: 500; line-height: 1.5;">
                    <b>CANNABAZE</b><br>
                    <b>Address</b>: United States, Canada<br>
                    <b>Mobile No.</b>: +1 (209) 655-0360<br>
                    <b>Email</b>: info@weedx.io<br>
                </p>
            </td>
        </tr>
    </table>
</section>
            </div>
        </div>
    </body>
</html>
    '''
    email_message.attach(MIMEText(email_content, "html"))

    # Send the email
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(email_from, password)
        server.sendmail(email_from, email_to, email_message.as_string())


