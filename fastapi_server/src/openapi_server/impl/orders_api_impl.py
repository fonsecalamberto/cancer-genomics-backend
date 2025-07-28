from typing import List, Optional
from bson import ObjectId

from cancer_genomics_api.apis.orders_api import BaseOrdersApi
from cancer_genomics_api.models.order import Order
from cancer_genomics_api.models.order_reference import OrderReference
from cancer_genomics_api.models.order_status import OrderStatus
from cancer_genomics_api.models.patient_reference import PatientReference
from cancer_genomics_api.models.batch_order_reference import BatchOrderReference
from cancer_genomics_api.models.sample_reference import SampleReference
from openapi_server.impl.odm_models import OrderDocument

class OrdersApiImpl(BaseOrdersApi):
    """
    Implementation of the Orders API
    """
    
    async def get_order_by_id(self, id: str) -> Order:
        """
        Retrieves an order's data from the system

        Args:
            id (str): The ID of the order

        Returns:
            Order: The order's data
        """        
        # Use aggregation pipeline to populate references
        pipeline = [
            {
                '$match': {
                    '_id': ObjectId(id)
                }
            },
            # Lookup patient data
            {
                '$lookup': {
                    'from': 'patients',
                    'let': { 'patient_id_str': { '$ifNull': ['$patient.id', None] } },
                    'pipeline': [
                        { '$match':
                            { '$expr':
                                { '$and': [
                                    { '$ne': ['$$patient_id_str', None] },
                                    { '$eq': [ { '$toString': '$_id' }, '$$patient_id_str' ] }
                                ]}
                            }
                        }
                    ],
                    'as': 'patientData'
                }
            },
            # Lookup batch order data
            {
                '$lookup': {
                    'from': 'batch_orders',
                    'let': { 'batch_order_id_str': { '$ifNull': ['$batchOrder.id', None] } },
                    'pipeline': [
                        { '$match':
                            { '$expr':
                                { '$and': [
                                    { '$ne': ['$$batch_order_id_str', None] },
                                    { '$eq': [ { '$toString': '$_id' }, '$$batch_order_id_str' ] }
                                ]}
                            }
                        }
                    ],
                    'as': 'batchOrderData'
                }
            },
            # Extract sample IDs from patient data and lookup samples
            {
                '$addFields': {
                    'patientSampleIds': {
                        '$cond': {
                            'if': { '$and': [
                                { '$gt': [{ '$size': '$patientData' }, 0] },
                                { '$isArray': { '$first': '$patientData.samples' } }
                            ]},
                            'then': { '$first': '$patientData.samples.id' },
                            'else': []
                        }
                    }
                }
            },
            # Lookup samples data
            {
                '$lookup': {
                    'from': 'samples',
                    'let': { 'sample_ids': '$patientSampleIds' },
                    'pipeline': [
                        { '$match':
                            { '$expr':
                                { '$in': [ { '$toString': '$_id' }, '$$sample_ids' ] }
                            }
                        }
                    ],
                    'as': 'samplesData'
                }
            },
            # Project the final structure
            {
                '$project': {
                    'orderCode': 1,
                    'status': 1,
                    'service': 1,
                    'patient': {
                        '$cond': {
                            'if': { '$gt': [ { '$size': '$patientData' }, 0 ] },
                            'then': {
                                'id': '$patient.id',
                                'data': { '$first': '$patientData' }
                            },
                            'else': '$patient'
                        }
                    },
                    'batchOrder': {
                        '$cond': {
                            'if': { '$gt': [ { '$size': '$batchOrderData' }, 0 ] },
                            'then': {
                                'id': '$batchOrder.id',
                                'data': { '$first': '$batchOrderData' }
                            },
                            'else': '$batchOrder'
                        }
                    },
                    'samples': {
                        '$cond': {
                            'if': { '$gt': [{ '$size': '$patientData' }, 0] },
                            'then': {
                                '$map': {
                                    'input': { '$ifNull': [{ '$first': '$patientData.samples' }, []] },
                                    'as': 'sampleRef',
                                    'in': {
                                        '$let': {
                                            'vars': {
                                                'matchedSample': {
                                                    '$arrayElemAt': [
                                                        {
                                                            '$filter': {
                                                                'input': '$samplesData',
                                                                'as': 'sd',
                                                                'cond': { '$eq': [ { '$toString': '$$sd._id' }, '$$sampleRef.id' ] }
                                                            }
                                                        },
                                                        0
                                                    ]
                                                }
                                            },
                                            'in': {
                                                '$cond': {
                                                    'if': { '$ne': [ '$$matchedSample', None ] },
                                                    'then': {
                                                        'id': '$$sampleRef.id',
                                                        'data': '$$matchedSample'
                                                    },
                                                    'else': '$$sampleRef'
                                                }
                                            }
                                        }
                                    }
                                }
                            },
                            'else': []
                        }
                    }
                }
            }
        ]
        
        result = await OrderDocument.aggregate(pipeline).to_list()
        
        if not result:
            return None
            
        order_data = result[0]
        
        # Create the Order object with populated references
        order = Order(
            orderCode=order_data.get('orderCode'),
            status=order_data.get('status'),
            service=order_data.get('service'),
            patient=PatientReference(**order_data['patient']) if order_data.get('patient') else None,
            batchOrder=BatchOrderReference(**order_data['batchOrder']) if order_data.get('batchOrder') else None,
            samples=[SampleReference(**sample) for sample in (order_data.get('samples') or [])]
        )
        
        return order
    
    async def get_orders(self, status: Optional[List[OrderStatus]], batch_order_ids: Optional[List[str]]) -> List[OrderReference]:
        """
        Retrieves all order data from the system

        Args:
            status (List[OrderStatus]): The status of the orders to retrieve
            batch_order_ids (List[str]): The IDs of the batch orders to retrieve
        Returns:
            List[OrderReference]: A list of references to all orders
        """     
        # Build query conditions
        query = {}
        if batch_order_ids:
            query["batchOrder.id"] = {
                "$in": batch_order_ids
            }

        if status:
            # convert status to list of strings
            status_strs = [s.value for s in status]
            query["status"] = {
                "$in": status_strs
            }

        # Build the aggregation pipeline
        pipeline = []
        
        # Add match stage if we have query conditions
        if query:
            pipeline.append({
                "$match": query
            })
            
        # Add lookup stages to populate references
        pipeline.extend([
            # Lookup patient data
            {
                '$lookup': {
                    'from': 'patients',
                    'let': { 'patient_id_str': { '$ifNull': ['$patient.id', None] } },
                    'pipeline': [
                        { '$match':
                            { '$expr':
                                { '$and': [
                                    { '$ne': ['$$patient_id_str', None] },
                                    { '$eq': [ { '$toString': '$_id' }, '$$patient_id_str' ] }
                                ]}
                            }
                        }
                    ],
                    'as': 'patientData'
                }
            },
            # Lookup batch order data
            {
                '$lookup': {
                    'from': 'batch_orders',
                    'let': { 'batch_order_id_str': { '$ifNull': ['$batchOrder.id', None] } },
                    'pipeline': [
                        { '$match':
                            { '$expr':
                                { '$and': [
                                    { '$ne': ['$$batch_order_id_str', None] },
                                    { '$eq': [ { '$toString': '$_id' }, '$$batch_order_id_str' ] }
                                ]}
                            }
                        }
                    ],
                    'as': 'batchOrderData'
                }
            },
            # Extract sample IDs from patient data and lookup samples
            {
                '$addFields': {
                    'patientSampleIds': {
                        '$cond': {
                            'if': { '$and': [
                                { '$gt': [{ '$size': '$patientData' }, 0] },
                                { '$isArray': { '$first': '$patientData.samples' } }
                            ]},
                            'then': { '$first': '$patientData.samples.id' },
                            'else': []
                        }
                    }
                }
            },
            # Lookup samples data
            {
                '$lookup': {
                    'from': 'samples',
                    'let': { 'sample_ids': '$patientSampleIds' },
                    'pipeline': [
                        { '$match':
                            { '$expr':
                                { '$in': [ { '$toString': '$_id' }, '$$sample_ids' ] }
                            }
                        }
                    ],
                    'as': 'samplesData'
                }
            },
            # Project the final structure
            {
                '$project': {
                    'id': { '$toString': '$_id' },
                    'data': {
                        'orderCode': '$orderCode',
                        'status': '$status',
                        'service': '$service',
                        'patient': {
                            '$cond': {
                                'if': { '$and': [
                                    { '$ne': ['$patient', None] },
                                    { '$gt': [ { '$size': '$patientData' }, 0 ] }
                                ]},
                                'then': {
                                    'id': '$patient.id',
                                    'data': { '$first': '$patientData' }
                                },
                                'else': '$patient'
                            }
                        },
                        'batchOrder': {
                            '$cond': {
                                'if': { '$and': [
                                    { '$ne': ['$batchOrder', None] },
                                    { '$gt': [ { '$size': '$batchOrderData' }, 0 ] }
                                ]},
                                'then': {
                                    'id': '$batchOrder.id',
                                    'data': { '$first': '$batchOrderData' }
                                },
                                'else': '$batchOrder'
                            }
                        },
                        'samples': {
                            '$cond': {
                                'if': { '$gt': [{ '$size': '$patientData' }, 0] },
                                'then': {
                                    '$map': {
                                        'input': { '$ifNull': [{ '$first': '$patientData.samples' }, []] },
                                        'as': 'sampleRef',
                                        'in': {
                                            '$let': {
                                                'vars': {
                                                    'matchedSample': {
                                                        '$arrayElemAt': [
                                                            {
                                                                '$filter': {
                                                                    'input': '$samplesData',
                                                                    'as': 'sd',
                                                                    'cond': { '$eq': [ { '$toString': '$$sd._id' }, '$$sampleRef.id' ] }
                                                                }
                                                            },
                                                            0
                                                        ]
                                                    }
                                                },
                                                'in': {
                                                    '$cond': {
                                                        'if': { '$ne': [ '$$matchedSample', None ] },
                                                        'then': {
                                                            'id': '$$sampleRef.id',
                                                            'data': '$$matchedSample'
                                                        },
                                                        'else': '$$sampleRef'
                                                    }
                                                }
                                            }
                                        }
                                    }
                                },
                                'else': []
                            }
                        }
                    }
                }
            }
        ])
        
        # Execute the aggregation
        result = await OrderDocument.aggregate(pipeline).to_list()
        
        # Convert results to OrderReference objects
        order_references = []
        for item in result:
            order_data = item['data']
            
            # Create the Order object with populated references
            order = Order(
                orderCode=order_data.get('orderCode'),
                status=order_data.get('status'),
                service=order_data.get('service'),
                patient=PatientReference(**order_data['patient']) if order_data.get('patient') else None,
                batchOrder=BatchOrderReference(**order_data['batchOrder']) if order_data.get('batchOrder') else None,
                samples=[SampleReference(**sample) for sample in (order_data.get('samples') or [])]
            )
            
            order_references.append(OrderReference(id=item['id'], data=order))
        
        return order_references