import uuid

from hmac import (
    compare_digest
)

from ipaddress import (
    ip_address
)

from re import (
    fullmatch
)

from fastapi import (
    APIRouter,
    HTTPException,
    Header,
    Depends
)

from pydantic import ( 
    BaseModel,
    Field,
    field_validator
)

from api.config import (
    APIKEY
)

from api.core.database import (
    db_add,
    db_remove,
    db_getall
)

async def verify(x_api_key: str = Header(...)):
    if not compare_digest(x_api_key.encode(), APIKEY.encode()):
        raise HTTPException(status_code=401, detail='Unauthorized request')

class AddService(BaseModel):
    address: str = Field(max_length=253)
    name: str = Field(min_length=1, max_length=50)

    @field_validator('address')
    def check_address(cls, address: str):
        try:
            ip_address(address)
        except ValueError:
            address.encode('idna')
            if not fullmatch(r'[\w.-]+', address):
                raise ValueError('Address must be a domain name or IP')
        return address

router = APIRouter(prefix='/service')

@router.post('/add')
async def service_add_handler(data: AddService, token: str = Depends(verify)):
    services = await db_getall()
    if {'address': data.address, 'name': data.name} in services.values():
        raise HTTPException(status_code=409, detail='This service is already added')
    id = uuid.uuid4()
    await db_add(str(id), data.address, data.name)
    return {'message': 'Successful!'}

@router.delete('/{id}')
async def service_delete_handler(id: str, token: str = Depends(verify)):
    isdone = await db_remove(id)
    if isdone == None:
        raise HTTPException(status_code=404, detail='This service id is not found')
    else:
        return {'message': 'Successful!'}

@router.get('/get')
async def service_get_handler(token: str = Depends(verify)):
    return await db_getall()
