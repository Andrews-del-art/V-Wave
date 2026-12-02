from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.lang import Builder
from kivymd.app import MDApp
from kivymd.uix.dialog import MDDialog
from kivymd.uix.card import MDCard
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.snackbar import MDSnackbar
from kivymd.uix.label import MDLabel
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty, ObjectProperty, NumericProperty, BooleanProperty
from kivy.core.window import Window
from kivymd.toast import toast
from kivy.clock import Clock
from voting_database import ManageVoting as mv
from database.admin_db import manage_database
import sqlite3
from launch_manager import LaunchUtilities
from wifi_tcp import WifiConnection

launch = LaunchUtilities()
# Load the KV files
Builder.load_file('UI/voting_login.kv')
#Builder.load_file('UI/votingInterface.kv')
Builder.load_file('UI/candidate_card.kv')


class VotingLoginScreen(Screen):
    """Login screen for voters"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = None
        self.max_attempts = 3
        self.login_attempts = 0
        self.app = MDApp.get_running_app()
        self.tunnel = self.app.return_connection()
        
    def on_enter(self):
        """Called when screen is entered"""
        self.clear_fields()
        self.reset_login_attempts()
    
    def validate_voter_login(self):       
        #try:
            # Initialize database if not already done
        if not self.db:
            portal_screen = self.app.sm.get_screen('portal')
            if portal_screen and portal_screen.db:
                self.db = manage_database(portal_screen.db) if LaunchUtilities().check_launched_path else None
                self.voteDB = mv(self.db)
                print(f"HOW IT READS THE VOTEDB -- {self.voteDB}")
                print(f'BIG ERROR HERE RIGHT NOW OVER HERE{self.voteDB}')
                
                print('database_initialized')
            else:
                self.show_message("Database not initialized. Please contact administrator.", "error")
                self.tunnel.send_message("FALSE")
                return False
            
            
        """Validate voter credentials"""
        from_rfid = self.check_and_verify_rfid()
        print(from_rfid)
        if from_rfid:
            self.ids.voter_id.text = from_rfid[1]
            self.ids.voter_pin.text = from_rfid[2]
        voter_id = self.ids.voter_id.text.strip()
        voter_pin = self.ids.voter_pin.text.strip()
        print(voter_id)
        print(voter_pin)
        
        
        if not voter_id or not voter_pin:
            self.show_message("Please enter both Voter ID and PIN", "error")
            self.tunnel.send_message('FALSE')
            return False
        if self.verify_voter_credentials(voter_id, voter_pin) == True:
            # Check if voter has already voted
            if self.has_voter_already_voted(voter_id):
                self.show_message("You have already cast your vote!", "warning")
                self.tunnel.send_message('FALSE')
                return False
            
        
            # Successful login
            self.show_message("Login successful! Redirecting to voting interface...", "success")
            self.tunnel.send_message('TRUE')
            Clock.schedule_once(lambda dt: self.proceed_to_voting(voter_id,voter_pin), 1.5)
            return True
        else:
            self.login_attempts += 1
            remaining = self.max_attempts - self.login_attempts
            
            if remaining > 0:
                self.show_message(f"Invalid credentials. {remaining} attempts remaining.", "error")
                self.tunnel.send_message('FALSE')
            else:
                self.show_message("Maximum login attempts exceeded. Access blocked.", "error")
                self.block_login_temporarily()
                self.tunnel.send_message('FALSE')
            
            return False
        
            
        '''except Exception as e:
            self.show_message(f"Login error: {str(e)}", "error")
            return False
    '''
    def verify_voter_credentials(self, voter_id, voter_pin):
        if hasattr(self,'voteDB'):
            if self.voteDB.validate_voter(voter_id,voter_pin):
                return True
            return False
    
    def check_and_verify_rfid(self):
        rfid_number = self.tunnel.receive_the_message()
        print(f'FROM LOGIN PORTAL {rfid_number}')
        if hasattr(self,'voteDB'):
            print('VERIFICATION HAS ATTRIBUTE')
            validate = self.voteDB.verify_rfid(rfid_number)
            print(validate)
            return validate
        else:
            print('LOGIN PORTAL DOES NOT HAVE ATRIBUTE...')
            
    def has_voter_already_voted(self, voter_id):
        """Check if voter has already cast their vote"""
        if hasattr(self,'voteDB'):
            if self.voteDB.hasVoted(voter_id):
                return True
        return False
    
    def proceed_to_voting(self, voter_id,pin):
        """Navigate to voting interface"""
        app = MDApp.get_running_app()
        voting_screen = app.sm.get_screen('vote_interface')
        if voting_screen:
            voting_screen.current_voter_id = voter_id
            voting_screen.current_voter_pin = pin
            voting_screen.load_voting_categories()
            app.switch_tab('vote_interface','right')
    
    def show_message(self, message, msg_type="info"):
        """Show message to user"""
        colors = {
            "success": [0, 0.8, 0, 1],
            "error": [0.8, 0, 0, 1],
            "warning": [0.8, 0.6, 0, 1],
            "info": [0, 0.5, 0.8, 1]
        }
        
        MDSnackbar(
            MDLabel(
                text=message,
                theme_text_color='Custom',
                text_color=[1, 1, 1, 1],
                halign='center',
                valign='center',
            ),
            md_bg_color=colors.get(msg_type, colors["info"]),
            pos_hint={'center_x': 0.5},
            size_hint_x=0.8,
        ).open()
    
    def clear_fields(self):
        """Clear input fields"""
        self.ids.voter_id.text = ""
        self.ids.voter_pin.text = ""
        self.ids.voter_id.error = False
        self.ids.voter_pin.error = False
    
    def reset_login_attempts(self):
        """Reset login attempts counter"""
        self.login_attempts = 0
    
    def block_login_temporarily(self):
        """Temporarily block login after max attempts"""
        self.ids.login_button.disabled = True
        self.ids.voter_id.disabled = True
        self.ids.voter_pin.disabled = True
        
        # Re-enable after 30 seconds
        Clock.schedule_once(self.unblock_login, 30)
    
    def unblock_login(self, dt):
        """Unblock login after timeout"""
        self.ids.login_button.disabled = False
        self.ids.voter_id.disabled = False
        self.ids.voter_pin.disabled = False
        self.reset_login_attempts()
        self.show_message("Login re-enabled. Please try again.", "info")
    
    def go_back_to_main(self):
        """Return to main/nominee screen"""
        app = MDApp.get_running_app()
        app.switch_tab('nominee','left')


class CandidateVotingCard(MDCard):
    """Card widget for displaying candidates during voting"""
    
    candidate_name = StringProperty()
    candidate_age = StringProperty()
    candidate_image = StringProperty()
    candidate_category = StringProperty()
    candidate_id = NumericProperty()
    is_selected = BooleanProperty(False)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.register_event_type('on_candidate_select')
        self.elevation = 2
        self.radius = [10]
        self.md_bg_color = [1, 1, 1, 1]
    
    def on_candidate_select(self, candidate_data):
        """Event fired when candidate is selected"""
        pass
    
    def select_candidate(self):
        """Handle candidate selection"""
        candidate_data = {
            'id': self.candidate_id,
            'name': self.candidate_name,
            'category': self.candidate_category,
            'image': self.candidate_image
        }
        self.dispatch('on_candidate_select', candidate_data)
    
    def update_selection_state(self, selected):
        """Update visual state based on selection"""
        self.is_selected = selected
        if selected:
            self.md_bg_color = [0.8, 0.9, 1, 1]  # Light blue
            self.elevation = 8
        else:
            self.md_bg_color = [1, 1, 1, 1]  # White
            self.elevation = 2



class VotingInterfaceScreen(Screen):
    """Main voting interface screen"""
    
    current_voter_id = StringProperty("")
    current_voter_pin = StringProperty('')
    current_category = StringProperty("")
    total_categories = NumericProperty(0)
    current_category_index = NumericProperty(0)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = None
        self.categories = []
        self.selected_candidates = {}  # {category: candidate_data}
        self.voting_complete = False
        self.vote_db = None
    
    def on_enter(self):
        """Called when screen is entered"""
        print(f"DEBUG: on_enter called, current_voter_id: {self.current_voter_id}")
        
        if not self.current_voter_id:
            # If no voter logged in, redirect to login
            print("DEBUG: No voter ID, redirecting to login")
            app = MDApp.get_running_app()
            app.switch_tab('voting_login','left')
            return
        
        self.setup_voting_interface()
    
    def setup_voting_interface(self):
        """Initialize voting interface"""
        try:
            print("DEBUG: Setting up voting interface...")
            
            # Get database reference
            app = MDApp.get_running_app()
            portal_screen = app.sm.get_screen('portal')
            
            print(f"DEBUG: Portal screen found: {portal_screen is not None}")
            print(f"DEBUG: Portal screen has db: {portal_screen and hasattr(portal_screen, 'db') and portal_screen.db is not None}")
            
            if portal_screen and portal_screen.db:
                print(f'DB -- {portal_screen.db}')
                self.db = manage_database(portal_screen.db)
                self.vote_db = mv(self.db)
                print(f"DEBUG: Database assigned: {self.db is not None}")
                print(f"DEBUG: Database type: {type(self.db)}")
                
                # Check if database has the required method
                if hasattr(self.db, 'fetch_all_categories'):
                    print("DEBUG: Database has fetch_all_categories method")
                    self.load_voting_categories()
                else:
                    print("ERROR: Database doesn't have fetch_all_categories method")
                    self.show_message("Database method not found", "error")
            else:
                print('ERROR: Database not gotten - portal screen or db is None')
                self.show_message("Database connection failed", "error")
                return
            
            self.update_voter_info()
            self.update_progress()
            
        except Exception as e:
            print(f"ERROR: Setup error: {str(e)}")
            import traceback
            traceback.print_exc()
            self.show_message(f"Setup error: {str(e)}", "error")
    
    def load_voting_categories(self):
        """Load all available voting categories"""
        try:
            print("DEBUG: Loading voting categories...")
            
            if not self.db:
                print("ERROR: No database connection")
                self.show_message("No database connection", "error")
                return
            
            print("DEBUG: Calling fetch_all_categories...")
            self.categories = self.db.fetch_all_categories()
            
            print(f'DEBUG: Categories fetched: {self.categories}')
            print(f'DEBUG: Categories type: {type(self.categories)}')
            print(f'DEBUG: Categories length: {len(self.categories) if self.categories else "None or empty"}')
            
            if self.categories:
                self.total_categories = len(self.categories)
                print(f'DEBUG: Total categories set to: {self.total_categories}')
                
                self.current_category_index = 0
                print("DEBUG: Loading first category candidates...")
                self.load_category_candidates(0)
                print('DEBUG: First category loaded successfully')
            else:
                print("WARNING: No categories found in database")
                self.show_message("No voting categories available", "warning")
            
        except AttributeError as e:
            print(f"ERROR: Database method error: {str(e)}")
            self.show_message("Database method not available", "error")
        except Exception as e:
            print(f"ERROR: Error loading categories: {str(e)}")
            import traceback
            traceback.print_exc()
            self.show_message(f"Error loading categories: {str(e)}", "error")
    
    def load_category_candidates(self, category_index):
        """Load candidates for specific category"""
        print(f"DEBUG: Loading candidates for category index: {category_index}")
        
        if not (0 <= category_index < len(self.categories)):
            print(f"ERROR: Invalid category index: {category_index}, total categories: {len(self.categories)}")
            return
            
        category = self.categories[category_index]
        print(f"DEBUG: Loading category: {category}")
        
        self.current_category = category
        self.current_category_index = category_index
        
        # Clear existing candidates
        if hasattr(self.ids, 'candidates_container'):
            self.ids.candidates_container.clear_widgets()
            print("DEBUG: Cleared existing candidates")
        else:
            print("ERROR: candidates_container not found in ids")
        
        # Load candidates from database
        try:
            if not hasattr(self.db, 'categorize_candidates'):
                print("ERROR: Database doesn't have categorize_candidates method")
                return
                
            candidates = self.db.categorize_candidates(category)
            print(f"DEBUG: Found {len(candidates) if candidates else 0} candidates for category {category}")
            
            if not candidates:
                print(f"WARNING: No candidates found for category: {category}")
                self.show_message(f"No candidates found for {category}", "warning")
                return
            
            for i, candidate in enumerate(candidates):
                print(f"DEBUG: Processing candidate {i+1}: {candidate}")
                
                card = CandidateVotingCard(
                    candidate_id=candidate[0],
                    candidate_name=candidate[1],
                    candidate_age=str(candidate[2]),
                    candidate_image=candidate[8] if len(candidate) > 8 else "",
                    candidate_category=category
                )
                
                # Check if already selected
                if category in self.selected_candidates:
                    if self.selected_candidates[category]['id'] == candidate[0]:
                        card.update_selection_state(True)
                
                card.bind(on_candidate_select=self.on_candidate_selected)
                self.ids.candidates_container.add_widget(card)
            
            print(f"DEBUG: Added {len(candidates)} candidate cards")
            
            self.update_category_info()
            self.update_navigation_buttons()
            
        except Exception as e:
            print(f"ERROR: Error loading candidates: {str(e)}")
            import traceback
            traceback.print_exc()
            self.show_message(f"Error loading candidates: {str(e)}", "error")
    
    # Fix the vote submission bug
    def submit_votes(self):
        """Submit all votes to database"""
        try:
            if not self.selected_candidates:
                self.show_message("No votes to submit", "warning")
                return
            
            print("DEBUG: Submitting votes...")
            
            # Initialize vote_db if not already done
            if not self.vote_db:
                print("ERROR: vote_db is not initialized")
                self.show_message("Vote database not initialized", "error")
                return
            
            # Submit votes to database
            for category, candidate in self.selected_candidates.items():
                print(f'DEBUG: Submitting vote - category: {category}, candidate_id: {candidate["id"]}, voter_id: {self.current_voter_id}')
                
                # Fixed the key access bug
                vote_report = self.vote_db.cast_vote(self.current_voter_id, candidate["id"], category)
                if vote_report == True:
                    pass
                else:
                    self.show_message(vote_report,'error')
            
            # Mark voter as having voted (uncomment when ready)
            self.vote_db.mark_as_voted(self.current_voter_id,self.current_voter_pin)
            print("DEBUG: All votes submitted successfully")
            self.show_success_message()
            
        except KeyError as e:
            print(f"ERROR: Key error in candidate data: {str(e)}")
            self.show_message(f"Data error: {str(e)}", "error")
        except Exception as e:
            print(f"ERROR: Error submitting votes: {str(e)}")
            import traceback
            traceback.print_exc()
            self.show_message(f"Error submitting votes: {str(e)}", "error")
    
    # Rest of the methods remain the same...
    def on_candidate_selected(self, instance, candidate_data):
        """Handle candidate selection"""
        category = candidate_data['category']
        
        # Update selection
        self.selected_candidates[category] = candidate_data
        
        # Update visual states
        for child in self.ids.candidates_container.children:
            if isinstance(child, CandidateVotingCard):
                if child.candidate_id == candidate_data['id']:
                    child.update_selection_state(True)
                else:
                    child.update_selection_state(False)
        
        self.show_message(f"Selected: {candidate_data['name']}", "success")
        self.update_progress()
    
    def next_category(self):
        """Move to next category"""
        if self.current_category_index < len(self.categories) - 1:
            self.load_category_candidates(self.current_category_index + 1)
    
    def previous_category(self):
        """Move to previous category"""
        if self.current_category_index > 0:
            self.load_category_candidates(self.current_category_index - 1)
    
    def update_category_info(self):
        """Update category information display"""
        if hasattr(self.ids, 'category_title'):
            self.ids.category_title.text = f"Category: {self.current_category}"
        if hasattr(self.ids, 'category_progress'):
            self.ids.category_progress.text = f"{self.current_category_index + 1} of {self.total_categories}"
    
    def update_navigation_buttons(self):
        """Update navigation button states"""
        if hasattr(self.ids, 'prev_button'):
            self.ids.prev_button.disabled = (self.current_category_index == 0)
        if hasattr(self.ids, 'next_button'):
            self.ids.next_button.disabled = (self.current_category_index == len(self.categories) - 1)
    
    def update_progress(self):
        """Update voting progress"""
        completed = len(self.selected_candidates)
        total = self.total_categories
        
        if hasattr(self.ids, 'progress_label'):
            self.ids.progress_label.text = f"Progress: {completed}/{total} categories completed"
        
        # Enable submit button if all categories completed
        if hasattr(self.ids, 'submit_vote_button'):
            self.ids.submit_vote_button.disabled = (completed < total)

    def update_voter_info(self):
        """Update voter information display"""
        if hasattr(self.ids, 'voter_info'):
            self.ids.voter_info.text = f"Voter ID: {self.current_voter_id}"
    
    def review_votes(self):
        """Show vote review dialog"""
        if not self.selected_candidates:
            self.show_message("No votes to review", "warning")
            return
        
        # Create review content
        review_text = "Your Selected Candidates:\n\n"
        for category, candidate in self.selected_candidates.items():
            review_text += f"• {category}: {candidate['name']}\n"
        
        self.review_dialog = MDDialog(
            title="Review Your Votes",
            text=review_text,
            buttons=[
                MDFlatButton(
                    text="EDIT",
                    on_release=self.close_review_dialog
                ),
                MDRaisedButton(
                    text="CONFIRM & SUBMIT",
                    disabled = True if len(self.selected_candidates) < self.total_categories else False,
                    on_release=self.confirm_and_submit_votes
                ),
            ],
        )
        self.review_dialog.open()
    
    def close_review_dialog(self, *args):
        """Close review dialog"""
        if hasattr(self, 'review_dialog'):
            self.review_dialog.dismiss()
    
    def confirm_and_submit_votes(self, *args):
        """Submit the votes"""
        self.close_review_dialog()
        self.submit_votes()
    
    def show_success_message(self):
        """Show voting success message and redirect"""
        self.success_dialog = MDDialog(
            title="Vote Submitted Successfully!",
            text="Thank you for participating in the election. Your vote has been recorded.",
            buttons=[
                MDRaisedButton(
                    text="EXIT",
                    on_release=self.exit_voting_system
                ),
            ],
        )
        self.success_dialog.open()
    
    def exit_voting_system(self, *args):
        """Exit voting system and return to main screen"""
        # Clear voter data
        self.current_voter_id = ""
        self.selected_candidates = {}
        self.voting_complete = False
        
        # Return to nominee screen
        app = MDApp.get_running_app()
        app.switch_tab('voting_login','left')
        if hasattr(self,'success_dialog'):
            self.success_dialog.dismiss()

    def logout_voter(self):
        """Logout current voter"""
        logout_dialog = MDDialog(
            title="Confirm Logout",
            text="Are you sure you want to logout? Your progress will be lost.",
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    on_release=lambda x: logout_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="LOGOUT",
                    on_release=lambda x: (logout_dialog.dismiss(), self.exit_voting_system())
                ),
            ],
        )
        logout_dialog.open()
    
    def show_message(self, message, msg_type="info"):
        """Show message to user"""
        colors = {
            "success": [0, 0.8, 0, 1],
            "error": [0.8, 0, 0, 1],
            "warning": [0.8, 0.6, 0, 1],
            "info": [0, 0.5, 0.8, 1]
        }
        
        MDSnackbar(
            MDLabel(
                text=message,
                theme_text_color='Custom',
                text_color=[1, 1, 1, 1],
                halign='center',
                valign='center',
            ),
            duration = 1,
            md_bg_color=colors.get(msg_type, colors["info"]),
            pos_hint={'center_x': 0.5},
            size_hint_x=0.8,
        ).open()