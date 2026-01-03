from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Note, User
from datetime import datetime
from config import Config

notes_bp = Blueprint('notes', __name__, url_prefix='/api/notes')


def verify_note_ownership(note_id):
    """
    Verify that the current authenticated user owns the specified note.
    
    Args:
        note_id: ID of the note to verify ownership for
    
    Returns:
        tuple: (note_object, None, None) if user owns note
               (None, error_response, 403) if user doesn't own note
               Raises 404 if note doesn't exist
    """
    current_user_id = get_jwt_identity()
    note = Note.query.get_or_404(note_id)
    
    if note.user_id != current_user_id:
        return None, jsonify({'error': 'Access denied. You do not own this note.'}), 403
    
    return note, None, None


@notes_bp.route('', methods=['GET'])
@jwt_required()
def get_notes():
    """
    Get all notes for the current authenticated user with pagination.
    
    Query parameters:
        - page (int): Page number (default: 1)
        - per_page (int): Items per page (default: 10, max: 100)
    
    Requires:
        Authorization header with Bearer access_token
    
    Returns:
        JSON response with notes array and pagination metadata
        Status: 200 OK
    """
    current_user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', Config.NOTES_PER_PAGE, type=int)
    
    if per_page > 100:
        per_page = 100
    if per_page < 1:
        per_page = Config.NOTES_PER_PAGE
    
    pagination = Note.query.filter_by(user_id=current_user_id)\
        .order_by(Note.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    notes = pagination.items
    
    return jsonify({
        'notes': [note.to_dict() for note in notes],
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': pagination.total,
            'pages': pagination.pages,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev
        }
    }), 200


@notes_bp.route('/<int:note_id>', methods=['GET'])
@jwt_required()
def get_note(note_id):
    """
    Get a specific note by ID.
    
    Requires:
        Authorization header with Bearer access_token
        User must own the note
    
    Returns:
        JSON response with note data
        Status: 200 OK on success, 403 if user doesn't own note, 404 if note not found
    """
    note, error_response, status_code = verify_note_ownership(note_id)
    if error_response:
        return error_response, status_code
    
    return jsonify({
        'note': note.to_dict()
    }), 200


@notes_bp.route('', methods=['POST'])
@jwt_required()
def create_note():
    """
    Create a new note for the current authenticated user.
    
    Request body:
        - title (str, required): Note title (max 200 characters)
        - content (str, optional): Note content
    
    Requires:
        Authorization header with Bearer access_token
    
    Returns:
        JSON response with created note data
        Status: 201 Created on success, 400 on validation error
    """
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    title = data.get('title')
    content = data.get('content', '')
    
    if not title:
        return jsonify({'error': 'Title is required'}), 400
    
    if len(title) > 200:
        return jsonify({'error': 'Title must be 200 characters or less'}), 400
    
    try:
        note = Note(
            title=title,
            content=content,
            user_id=current_user_id
        )
        db.session.add(note)
        db.session.commit()
        
        return jsonify({
            'message': 'Note created successfully',
            'note': note.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create note', 'details': str(e)}), 500


@notes_bp.route('/<int:note_id>', methods=['PUT'])
@jwt_required()
def update_note(note_id):
    """
    Update an existing note.
    
    Request body:
        - title (str, optional): New note title (max 200 characters)
        - content (str, optional): New note content
    
    Requires:
        Authorization header with Bearer access_token
        User must own the note
    
    Returns:
        JSON response with updated note data
        Status: 200 OK on success, 403 if user doesn't own note, 404 if note not found
    """
    note, error_response, status_code = verify_note_ownership(note_id)
    if error_response:
        return error_response, status_code
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    title = data.get('title')
    content = data.get('content')
    
    if title is not None:
        if not title:
            return jsonify({'error': 'Title cannot be empty'}), 400
        if len(title) > 200:
            return jsonify({'error': 'Title must be 200 characters or less'}), 400
        note.title = title
    
    if content is not None:
        note.content = content
    
    try:
        note.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Note updated successfully',
            'note': note.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update note', 'details': str(e)}), 500


@notes_bp.route('/<int:note_id>', methods=['DELETE'])
@jwt_required()
def delete_note(note_id):
    """
    Delete a note.
    
    Requires:
        Authorization header with Bearer access_token
        User must own the note
    
    Returns:
        JSON response with success message
        Status: 200 OK on success, 403 if user doesn't own note, 404 if note not found
    """
    note, error_response, status_code = verify_note_ownership(note_id)
    if error_response:
        return error_response, status_code
    
    try:
        db.session.delete(note)
        db.session.commit()
        
        return jsonify({
            'message': 'Note deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete note', 'details': str(e)}), 500

