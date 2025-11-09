#!/bin/bash

# Local folder to copy
LOCAL_DIR=/home/mariolanda/django/djangotutorial/data_exports

# Destination folder in HDFS
HDFS_DIR=/home/mariolanda/django/datalake/rdv

#echo  "Creating HDFS directory if it doesn't exist..."
#hdfs dfs -mkdir -p $HDFS_DIR

echo "Copying files from $LOCAL_DIR to $HDFS_DIR ..."
hdfs dfs -copyFromLocal -f $LOCAL_DIR/* $HDFS_DIR/

echo "✅ Copy completed. Listing HDFS folder contents:"
hdfs dfs -ls $HDFS_DIR
