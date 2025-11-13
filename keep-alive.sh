#!/bin/bash
ps -ef | grep accesoweb |grep -v grep > /dev/null
if [ $? != 0 ]
then
       sudo systemctl restart accesoweb > /dev/null 
fi
ps -ef | grep acceso |grep -v grep > /dev/null
if [ $? != 0 ]
then
       sudo systemctl restart acceso > /dev/null 
fi

