import odoo
from odoo import http, fields
from odoo.http import request
import json
import hmac
from functools import wraps
from datetime import datetime
import pytz
class RealEstateAPI(http.Controller):

    @http.route('/api/properties/<int:property_id>', type='http', auth='public', methods=['GET'], csrf=False)
# @validate_token
    def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/23
        """
        try:
            today = datetime.now(pytz.timezone('Africa/Cairo'))
            if today.weekday() == 2:  # Monday=0, Wednesday=2
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Service is available only on Wednesday'}),
                    headers=[('Content-Type', 'application/json')],
                    status=403,
                )
            prop = request.env['real_estate.property'].sudo().browse(property_id)
            
            if not prop.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': prop.id,
                    'name': prop.name,
                    'description': prop.description,
                    'price': prop.price,
                    'state': prop.state if hasattr(prop, 'state') else ('available' if prop.available else 'rented')
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

    @http.route('/api/tenants/<int:tenant_id>', type='http', auth='public', methods=['GET'], csrf=False)
# @validate_token
    def get_tenant(self, tenant_id):
        try:
            tenant = request.env['real_estate.tenant'].sudo().browse(tenant_id)
            
            if not tenant.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Tenant not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': tenant.id,
                    'name': tenant.name,
                    'email': tenant.email,
                    'date_joined': tenant.date_joined.isoformat(),
                    'state': tenant.state if hasattr(tenant, 'state') else ('active' if tenant.active else 'rented')
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

    @http.route('/api/leases/<int:lease_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
    def get_lease(self, lease_id):
            try:
                lease = request.env['real_estate.lease'].sudo().browse(lease_id)
                
                if not lease.exists():
                    return request.make_response(
                        json.dumps({'status': 'error', 'message': 'Lease not found'}),
                        headers={'Content-Type': 'application/json'}
                    )
                data = {
                    'status': 'success',
                    'data': {
                        'id': lease.id,
                        'Tenant Name': lease.tenant_id.name,
                        'property Name': lease.property_id.name,
                        'start_date': lease.start_date.isoformat(),
                        'end_date': lease.end_date.isoformat(),
                        'state': lease.state,
                        'payments' : [{
                             'name' : payment.name
                        }for payment in lease.payment_ids],
                        'maintenance_requests' : [{
                            'name' : request.name
                        }for request in lease.maintenance_ids],
                        
                    }
                }
                return request.make_response(
                    json.dumps(data),
                    headers={'Content-Type': 'application/json'}
                )
            except Exception as e:
                return request.make_response(
                    json.dumps({'status': 'error', 'message': str(e)}),
                    headers={'Content-Type': 'application/json'}
                )

    @http.route('/api/payments/<int:payment_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
    def get_payments(self, payment_id):
            try:
                payment = request.env['lease.payment'].sudo().browse(payment_id)
                
                if not payment.exists():
                    return request.make_response(
                        json.dumps({'status': 'error', 'message': 'Payment not found'}),
                        headers={'Content-Type': 'application/json'}
                    )
                data = {
                    'status': 'success',
                    'data': {
                        'id': payment.id,
                        'Tenant Name': payment.lease_id.tenant_id.name,
                        'property Name': payment.lease_id.property_id.name,
                        'due_date': payment.due_date.isoformat(),
                        'amount': payment.amount
                    }
                }
                return request.make_response(
                    json.dumps(data),
                    headers={'Content-Type': 'application/json'}
                )
            except Exception as e:
                return request.make_response(
                    json.dumps({'status': 'error', 'message': str(e)}),
                    headers={'Content-Type': 'application/json'}
                )

    @http.route('/api/contacts/', type='http', auth='public', methods=['GET'], csrf=False)
        # @validate_token
    def get_res_partner(self):
                try:
                    contacts = request.env['res.partner'].sudo().search([('is_tenant', '=', True)])
                    
                    if not contacts.exists():
                        return request.make_response(
                            json.dumps({'status': 'error', 'message': 'Contacts not found'}),
                            headers={'Content-Type': 'application/json'}
                        )
                    data = {
                        'status': 'success',
                        'data': [{
                                'id': contact.id,
                                'tenant_name': contact.name,
                                } for contact in contacts],
                        }
                    return request.make_response(
                        json.dumps(data),
                        headers={'Content-Type': 'application/json'}
                    )
                except Exception as e:
                    return request.make_response(
                        json.dumps({'status': 'error', 'message': str(e)}),
                        headers={'Content-Type': 'application/json'}
                    )
                    
                    
    @http.route('/api/properties/create', type='json', auth='public', methods=['POST'], csrf=False)
    def create_property(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('name') :
                return {
                    'status': 'error',
                    'message': 'Name are required'
                }
                
            if  not params.get('price'):
                return {
                    'status': 'error',
                    'message': 'price are required'
                }
            if not params.get("external_id"):
                return {
                    'status': 'error',
                    'message': 'Extenal are required'
                }
                
                
                
            property_obj = request.env['real_estate.property'].sudo().create({
                'name': params.get('name'),
                'price': params.get('price'),
                'bedrooms': params.get('bedrooms', 0),
                'property_type': params.get('property_type', 'house'),
                'external_id': params.get('external_id'),
            })
            return {
                'status': 'success',
                'message': 'Property created successfully',
                'data': {
                    'property_id': property_obj.id,
                    'name': property_obj.name,
                    'external_id': property_obj.external_id
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
            
            
    @http.route('/api/tenants/create', type='json', auth='public', methods=['POST'], csrf=False)
    def create_tenant(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs)

            if not params.get('name'):
                return {
                    'status': 'error',
                    'message': 'Name is required'
                }

            if not params.get('email'):
                return {
                    'status': 'error',
                    'message': 'Email is required'
                }

            if not params.get('phone'):
                return {
                    'status': 'error',
                    'message': 'Phone is required'
                }

            if not params.get('external_id'):
                return {
                    'status': 'error',
                    'message': 'External ID is required'
                }

            tenant_obj = request.env['real_estate.tenant'].sudo().create({
                'name': params.get('name'),
                'email': params.get('email'),
                'property_type': params.get('property_type'),
                'phone': params.get('phone'),
                'external_id': params.get('external_id'),
            })
            return {
                'status': 'success',
                'message': 'Tenant created successfully',
                'data': {
                    'tenant_id': tenant_obj.id,
                    'name': tenant_obj.name,
                    'external_id': tenant_obj.external_id
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
            
            
            
    @http.route('/api/properties/availbel/<int:property_id>', type='http', auth='public', methods=['POST'], csrf=False)
# @validate_token
    def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/23
        """
        try:
            # today = datetime.now(pytz.timezone('Africa/Cairo'))
            # if today.weekday() == 2:  # Monday=0, Wednesday=2
            #     return request.make_response(
            #         json.dumps({'status': 'error', 'message': 'Service is available only on Wednesday'}),
            #         headers=[('Content-Type', 'application/json')],
            #         status=403,
            #     )
            prop = request.env['real_estate.property'].sudo().browse(property_id)
            prop.mark_as_available()
            
            if not prop.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'message':'The mark as available'
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )
            
            
            
            
            
    @http.route('/api/leases/markatrisk/(<int:lease_id>', type='http', auth='public', methods=['POST'], csrf=False)
    # @validate_token
    def get_lease(self, lease_id):
            try:
                lease = request.env['real_estate.lease'].sudo().browse(lease_id)
                lease.action_at_risk()
                
                if not lease.exists():
                    return request.make_response(
                        json.dumps({'status': 'error', 'message': 'Lease not found'}),
                        headers={'Content-Type': 'application/json'}
                    )
                data = {
                    'message':'The mark as risk'
                   
                }
                return request.make_response(
                    json.dumps(data),
                    headers={'Content-Type': 'application/json'}
                )
            except Exception as e:
                return request.make_response(
                    json.dumps({'status': 'error', 'message': str(e)}),
                    headers={'Content-Type': 'application/json'}
                )
                
                
                
                
                
                
                
                
                
    @http.route('/api/payments/create', type='json', auth='public', methods=['POST'], csrf=False)
    def create_payments(self, **kwargs):
                try:
                    params = kwargs.get('params', kwargs)
                    if not params.get('lease_id'):
                        return {
                            'status': 'error',
                            'message': ' Lease_id are required'
                        }
                    if not params.get('due_date') :
                        return {
                            'status': 'error',
                            'message': 'Due_date are required'
                        }
                    if not params.get('amount') :
                        return {
                            'status': 'error',
                            'message': 'Amount are required'
                        }
                        
                    payment_obj = request.env['lease.payment'].sudo().create({

                        'lease_id': params.get('lease_id'),
                        'due_date': params.get('due_date'),
                        'amount': params.get('amount'),
                    })
                    return {
                        'status': 'success',
                        'message': 'Payment created successfully',
                        'data': {
                             'name' : payment_obj.name,
                            'lease_id': payment_obj.lease_id,
                            'due_date': payment_obj.due_date,
                            'amount': payment_obj.amount
                        }
                    }
                except Exception as e:
                    return {
                        'status': 'error',
                        'message': str(e)
                    }
                    
                    
    @http.route('/api/properties/list', type='json', auth='public', methods=['POST'], csrf=False)
    def list_properties(self, **kwargs):
        try:
            params = kwargs
            domain = []
            if params.get('min_price'):
                domain.append(('price', '>=', params['min_price']))
            if params.get('max_price'):
                domain.append(('price', '<=', params['max_price']))
            if params.get('property_type'):
                domain.append(('property_type', '=', params['property_type']))
            
            properties = request.env['real_estate.property'].sudo().search(
                domain, 
            )
            data = []
            for prop in properties:
                data.append({
                    'id': prop.id,
                    'name': prop.name,
                    'price': prop.price,
                    'bedrooms': prop.bedrooms,
                    'property_type': prop.property_type,
                    'available': prop.available,
                })
            
            return {
                'status': 'success',
                'count': len(data),
                'data': data
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
            
            
            
    @http.route('/api/tenants/list', type='json', auth='public', methods=['POST'], csrf=False)
    def list_properties(self, **kwargs):
        try:
            params = kwargs
            domain = []
            if params.get('phone'):
                domain.append(('phone', '=', params['phone']))

            
            tenants = request.env['real_estate.tenant'].sudo().search(
                domain, 
            )
            data = []
            for prop in tenants:
                data.append({
                    'phone': prop.phone,

                })
            
            return {
                'status': 'success',
                'count': len(data),
                'data': data
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }