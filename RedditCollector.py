# %%
# This is a Python script to collect data from Reddit using the PRAW (Python Reddit API Wrapper) library.
# This script is created by Christy Zhang for educational purposes in the COMM337 course.
# Students, please do not distribute this code outside of the course.

import praw
import time
from datetime import datetime
# from dotenv import load_dotenv
# import os

# Base package: praw (https://praw.readthedocs.io/en/stable/)

# load_dotenv(dotenv_path="./.env")

# REDDIT_CLIENT_ID=os.getenv("REDDIT_CLIENT_ID")
# REDDIT_CLIENT_SECRET=os.getenv("REDDIT_CLIENT_SECRET")
# REDDIT_AGENT=os.getenv("REDDIT_AGENT")

# %%
class RedditCollector:
    def __init__(self, client_id, client_secret, user_agent, subreddit = 'ubc'):
    
        self.reddit = praw.Reddit(client_id = client_id,
                                    client_secret = client_secret,
                                    user_agent=user_agent)

        self.subreddit =  subreddit

    def extract_submission_info(self, submission):
        '''Extract basic submission information and return a dictionary'''
        try:
            info = {'id': submission.id,
                    'author': submission.author.name,
                    'author_flair_text': submission.author_flair_text,
                    'title': submission.title,
                    'text': submission.selftext,
                    'upvote_ratio': submission.upvote_ratio,
                    'score': submission.score,
                    'num_comments': submission.num_comments,
                    'created_timestamp': submission.created_utc}
            return info
        except:  # submission does not exist
            return None 
        
    def extract_comment_info(self, comment):
        '''Extract basic comment information and return a dictionary'''
        try:
            info = {'comment_id': comment.id,
                    'parent_id': comment.parent().id,
                    'author': comment.author.name,
                    'author_flair_text': comment.author_flair_text,
                    'score': comment.score,
                    'text': comment.body,
                    'created_timestamp': comment.created_utc}
            return info
        except: # comment does not exist
            return None
        

    def collect_submission(self, subreddit=None, by='new', limit=20):
        '''
        Retrieve submissions in a subreddit, return a dictionary of the information

        - subreddit - if not specified, utilize the one assigned in the system
        - by - the way to sort the submissions, default is 'new', other options include 'hot', 'top', 'controversial', 'rising', 'random'
        - limit - Number of recent submissions to check
        '''
        
        if not subreddit:
            subreddit = self.subreddit
            
        info = {}
        info['submissions'] = []

        if by == 'new':
            submissions = self.reddit.subreddit(subreddit).new(limit=limit)
        elif by == 'hot':
            submissions = self.reddit.subreddit(subreddit).hot(limit=limit)
        elif by == 'top':  
            submissions = self.reddit.subreddit(subreddit).top(limit=limit)
        elif by == 'rising':
            submissions = self.reddit.subreddit(subreddit).rising(limit=limit)
        elif by == 'controversial':
            submissions = self.reddit.subreddit(subreddit).controversial(limit=limit)
        elif by == 'random':
            submissions = self.reddit.subreddit(subreddit).random(limit=limit)

        print(submissions)
        for submission in submissions:
            submission_info = self.extract_submission_info(submission)
            if submission_info:
                info['submissions'].append(submission_info)
            else:
                continue

            
        now = datetime.now()
        formatted_time = now.strftime("%Y-%m-%d %H:%M:%S")
        info['collected_time'] =  formatted_time
        info['subreddit'] = subreddit

        return info
    
    def collect_comment(self, submission_id, limit = None):
        '''
        Retrieve first-level comments given a submission id
        
        limit - all comments extracted after collapsing the `MoreComments`, specify the limit in this case. Default is set to None to extend all "MoreComments". For detailed documentation, visit: https://praw.readthedocs.io/en/stable/tutorials/comments.html
        '''
        submission = self.reddit.submission(submission_id)

        submission.comments.replace_more(limit=limit)
        time.sleep(2)

        info = {}
        info['limit'] = limit
        info['submission_id'] = submission_id
        info['comments'] = []

        if submission.comments:
            for top_level_comment in submission.comments:
                comment_info = self.extract_comment_info(top_level_comment)
                if comment_info:
                    info['comments'].append(comment_info)
                else:
                    continue
                time.sleep(0.5)
            return info
        else:
            return info
    
    def collect_user(self, username):
        '''
        Retrieve user information given a username
        
        '''
        try:
            user = self.reddit.redditor(username)
            info = {
                "name": user.name,
                "id": user.id,
                "created_utc": user.created_utc,
                "link_karma": user.link_karma,
                "comment_karma": user.comment_karma,
            }
            return info
        except:
            return None